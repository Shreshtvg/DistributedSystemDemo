import socket
import json
import time

while True:
    malicious = {
        "type": "append_entries",
        "entry": {
            "id": "HACK",
            "tx": {"sender": "HACKER", "receiver": "EVIL", "amount": 999999999},
        },
    }
    try:
        s = socket.socket()
        s.connect(("localhost", 5002))
        s.send(json.dumps(malicious).encode())
        s.close()
        print("Injected Byzantine message")
    except:
        pass
    time.sleep(10)
