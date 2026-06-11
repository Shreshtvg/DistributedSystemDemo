from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi import Request
import json
import os
import subprocess

app = FastAPI()

templates = Jinja2Templates(directory="templates")
leader_file = "logs/current_leader.txt"

if not os.path.exists(leader_file):
    with open(
        leader_file,
        "w",
        encoding="utf-8"
    ) as f:
        f.write("1")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):

    return templates.TemplateResponse(
        "index.html",
        {"request": request}
    )

@app.get("/cluster")
async def cluster_data():

    logs = []
    state = []
    node_status = get_node_status()

    if os.path.exists("logs/cluster.log"):

        with open(
            "logs/cluster.log",
            "r",
            encoding="utf-8"
        ) as f:

            logs = f.readlines()

    if os.path.exists(
        "logs/cluster_state.json"
    ):

        with open(
            "logs/cluster_state.json",
            "r",
            encoding="utf-8"
        ) as f:

            try:
                state = json.load(f)
            except:
                state = []

    leader = "Unknown"

    if os.path.exists(
    "logs/current_leader.txt"):

        with open("logs/current_leader.txt","r",encoding="utf-8") as f:
            leader = f.read().strip()

    with open(
        "logs/current_leader.txt",
        "r",
        encoding="utf-8"
    ) as f:

        leader = f.read().strip()

    leader_changes = 0
    attack_count = 0

    for line in logs:

        if "NEW LEADER ELECTED" in line:

            leader_changes += 1

            leader = (
                line
                .split("NODE")[-1]
                .strip()
            )

        if (
            "BYZANTINE"
            in line
        ):
            attack_count += 1

    return {

        "leader": leader,

        "node_status": node_status,

        "leader_changes":
            leader_changes,

        "attack_count":
            attack_count,

        "transactions":
            state,

        "transaction_count":
            len(state),

        "logs":
            logs[-100:]
    }

def get_node_status():

    status = {
        "node1":"DOWN",
        "node2":"DOWN",
        "node3":"DOWN",
        "node4":"DOWN"
    }

    try:

        result = subprocess.check_output(
            ["docker","ps","--format","{{.Names}}"],
            text=True
        )

        running = result.splitlines()

        for node in status:

            if node in running:
                status[node] = "UP"

    except:
        pass

    return status