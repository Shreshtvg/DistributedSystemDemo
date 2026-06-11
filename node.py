import socket
import threading
import json
import os
import time
import uuid
from pathlib import Path

from colorama import init, Fore

# ----------------------------------
# INIT
# ----------------------------------

init(autoreset=True)

NODE_ID = int(os.environ["NODE_ID"])
PORT = int(os.environ["PORT"])

PEERS = {1: ("node1", 5001), 2: ("node2", 5002), 3: ("node3", 5003), 4: ("node4", 5004)}

HEARTBEAT_INTERVAL = 2
HEARTBEAT_TIMEOUT = 8

leader_id = 1
term = 1

state_machine = []
log_entries = []

last_heartbeat = time.time()

# ----------------------------------
# LOGGING
# ----------------------------------

Path("logs").mkdir(exist_ok=True)
leader_file = "logs/current_leader.txt"

if not os.path.exists(leader_file):
    with open(
        leader_file,
        "w",
        encoding="utf-8"
    ) as f:
        f.write("1")


log_lock = threading.Lock()


def log(msg, color=Fore.GREEN):

    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")

    formatted = f"[{timestamp}] " f"[NODE {NODE_ID}] " f"{msg}"

    print(color + formatted)

    with log_lock:

        with open("logs/cluster.log", "a", encoding="utf-8") as f:

            f.write(formatted + "\n")


def save_cluster_state():

    try:

        with open("logs/cluster_state.json", "w", encoding="utf-8") as f:

            json.dump(state_machine, f, indent=4)

    except Exception as e:

        log(f"STATE SAVE ERROR {e}", Fore.RED)


# ----------------------------------
# HEARTBEATS
# ----------------------------------


def send_heartbeats():

    while True:

        if leader_id == NODE_ID:

            for pid, addr in PEERS.items():

                if pid == NODE_ID:
                    continue

                try:

                    s = socket.socket()

                    s.connect(addr)

                    payload = {"type": "heartbeat", "leader": NODE_ID, "term": term}

                    s.send(json.dumps(payload).encode())

                    s.close()

                except:
                    pass

            log("HEARTBEAT SENT", Fore.CYAN)

        time.sleep(HEARTBEAT_INTERVAL)


# ----------------------------------
# ELECTION
# ----------------------------------


def start_election():

    global leader_id

    log(
        "LEADER TIMEOUT DETECTED",
        Fore.YELLOW
    )

    alive_nodes = []

    for pid, addr in PEERS.items():

        try:

            s = socket.socket()

            s.settimeout(1)

            s.connect(addr)

            alive_nodes.append(pid)

            s.close()

        except:
            pass

    alive_nodes.append(NODE_ID)

    leader_id = min(alive_nodes)

    # NEW
    with open(
        "logs/current_leader.txt",
        "w",
        encoding="utf-8"
    ) as f:

        f.write(str(leader_id))

    log(
        f"NEW LEADER ELECTED -> NODE {leader_id}",
        Fore.MAGENTA
    )


def monitor_leader():

    global last_heartbeat

    while True:

        if NODE_ID != leader_id:

            if (time.time() - last_heartbeat) > HEARTBEAT_TIMEOUT:

                start_election()

        time.sleep(1)


# ----------------------------------
# REPLICATION
# ----------------------------------


def replicate_transaction(tx):

    global state_machine
    global log_entries

    tx_id = str(uuid.uuid4())

    entry = {"id": tx_id, "tx": tx}

    votes = 1

    log(f"PROPOSING TX {tx_id}", Fore.BLUE)

    for pid, addr in PEERS.items():

        if pid == NODE_ID:
            continue

        try:

            s = socket.socket()

            s.connect(addr)

            payload = {"type": "append_entries", "entry": entry}

            s.send(json.dumps(payload).encode())

            response = s.recv(1024)

            if response.decode() == "ACK":

                votes += 1

                log(f"ACK FROM NODE {pid}", Fore.GREEN)

            s.close()

        except:
            pass

    if votes >= 3:

        log_entries.append(entry)

        state_machine.append(tx)

        save_cluster_state()

        log(f"COMMITTED TX {tx_id}", Fore.GREEN)

    else:

        log(f"FAILED TX {tx_id}", Fore.RED)


# ----------------------------------
# REQUEST HANDLER
# ----------------------------------


def handle(conn):

    global last_heartbeat
    global leader_id

    try:

        raw = conn.recv(4096)

        if not raw:
            return

        msg = json.loads(raw.decode())

        mtype = msg.get("type")

        # ----------------------
        # HEARTBEAT
        # ----------------------

        if mtype == "heartbeat":
            with open("logs/current_leader.txt","w",encoding="utf-8") as f:
                f.write(str(msg["leader"]))

            last_heartbeat = time.time()

            leader_id = msg.get("leader")

            log(f"HEARTBEAT RECEIVED FROM LEADER {leader_id}", Fore.CYAN)

        # ----------------------
        # APPEND ENTRIES
        # ----------------------

        elif mtype == "append_entries":

            entry = msg.get("entry")

            if not entry:

                return

            if entry.get("id") == "HACK":

                log("BYZANTINE ATTACK DETECTED", Fore.RED)

                log("MESSAGE REJECTED", Fore.RED)

                return

            log(f"RECEIVED LOG {entry['id']}", Fore.BLUE)

            log_entries.append(entry)

            state_machine.append(entry["tx"])

            save_cluster_state()

            conn.send(b"ACK")

        # ----------------------
        # CLIENT REQUEST
        # ----------------------

        elif mtype == "client_request":

            if NODE_ID != leader_id:

                log("CLIENT REQUEST RECEIVED ON FOLLOWER", Fore.YELLOW)

                return

            log("CLIENT REQUEST RECEIVED", Fore.GREEN)

            replicate_transaction(msg["tx"])

        else:

            log(f"UNKNOWN MESSAGE TYPE {mtype}", Fore.RED)

    except Exception as e:

        log(f"HANDLE ERROR {e}", Fore.RED)

    finally:

        try:
            conn.close()
        except:
            pass


# ----------------------------------
# SERVER
# ----------------------------------


def server():

    s = socket.socket()

    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    s.bind(("0.0.0.0", PORT))

    s.listen()

    log(f"SERVER STARTED ON PORT {PORT}", Fore.GREEN)

    while True:

        conn, addr = s.accept()

        threading.Thread(target=handle, args=(conn,), daemon=True).start()


# ----------------------------------
# STARTUP
# ----------------------------------

if NODE_ID == 1:
    with open(
        "logs/current_leader.txt",
        "w",
        encoding="utf-8"
        ) as f:

        f.write("1")

    log("INITIAL LEADER", Fore.MAGENTA)

threading.Thread(target=send_heartbeats, daemon=True).start()

threading.Thread(target=monitor_leader, daemon=True).start()

server()
