# Resilient State Machine Replication using Paxos & PBFT Concepts

A Dockerized distributed consensus system that demonstrates fault-tolerant transaction replication, leader election, Byzantine fault detection, and real-time monitoring across multiple distributed nodes.

This project simulates how modern distributed systems maintain consistency and availability even when nodes fail or malicious actors attempt to inject invalid data.

---

## Features

* Multi-node distributed architecture
* Leader-based consensus
* Heartbeat monitoring
* Automatic leader election
* Transaction replication
* State machine replication
* Byzantine attack simulation
* Byzantine message detection
* Crash fault tolerance
* Chaos testing
* Real-time monitoring dashboard
* Centralized cluster logging
* Dockerized deployment
* RSA cryptographic signatures

---

## Architecture

```text
                    Client
                       |
                       v

                +-------------+
                |   Leader    |
                +-------------+
                  /    |    \

                 /     |     \

                v      v      v

             Node2  Node3  Node4

                       ^
                       |
                 Adversary

```

---

## Technology Stack

* Python 3.10
* Docker
* Docker Compose
* FastAPI
* TCP Socket Programming
* Cryptography
* PowerShell / WSL
* HTML
* JavaScript

---

## Project Structure

```text
DistributedSystem/

├── node.py
├── client.py
├── adversary.py
├── crypto_utils.py
├── dashboard.py
├── docker-compose.yml
├── start_all.ps1
├── stop_all.ps1
├── chaos.ps1
├── requirements.txt
├── logs/
│   ├── cluster.log
│   ├── cluster_state.json
│   └── current_leader.txt
│
└── templates/
    └── index.html
```

---

## Installation

Clone the repository:

```bash
git clone <repository-url>
cd DistributedSystem
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Running the Project

### Start Everything

```powershell
.\start_all.ps1
```

This automatically starts:

* Docker Cluster
* Client Transaction Generator
* Byzantine Adversary
* Dashboard Backend
* Browser Dashboard
* Chaos Testing

---

### Stop Everything

```powershell
.\stop_all.ps1
```

---

## Dashboard

Open:

```text
http://localhost:8000
```

---

## Dashboard Features

The dashboard provides real-time visibility into the cluster:

### Cluster Metrics

* Current Leader
* Total Transactions
* Byzantine Attacks
* Leader Elections

### Cluster Health

* Node1 Status
* Node2 Status
* Node3 Status
* Node4 Status

### Transaction Monitoring

Displays all committed transactions replicated across the cluster.

### Live Logs

Streams:

* Heartbeats
* Elections
* Replication Events
* Commit Events
* Byzantine Events

---

## Chaos Testing

Chaos testing continuously injects failures into the cluster.

### Behavior

```text
Random Node Selected
        ↓
Node Stopped
        ↓
Leader Election Triggered
        ↓
Node Restarted
        ↓
Cluster Recovery
```

Example:

```text
CHAOS EVENT

Stopping node3

Starting node3
```

This validates fault tolerance and recovery behavior.

---

## Transaction Flow

### Step 1

Client submits a transaction:

```text
Alice -> Bob : 50
```

### Step 2

Leader receives request:

```text
PROPOSING TX
```

### Step 3

Followers replicate transaction:

```text
RECEIVED LOG
```

### Step 4

Followers acknowledge:

```text
ACK FROM NODE 2
ACK FROM NODE 3
ACK FROM NODE 4
```

### Step 5

Transaction commits:

```text
COMMITTED TX
```

---

## Byzantine Fault Detection

The adversary injects malicious messages into the cluster.

Example:

```text
BYZANTINE ATTACK DETECTED
```

Invalid requests are rejected and not committed.

---

## Leader Election

When a leader becomes unavailable:

```text
LEADER TIMEOUT DETECTED
```

A new leader is selected:

```text
NEW LEADER ELECTED -> NODE 2
```

Cluster operation continues without interruption.

---

## Logging

### Cluster Logs

```text
logs/cluster.log
```

Contains:

* Heartbeats
* Elections
* Replication Events
* Commit Events
* Attack Events

### Replicated State

```text
logs/cluster_state.json
```

Contains the replicated state machine.

### Current Leader

```text
logs/current_leader.txt
```

Stores the active leader used by the dashboard.

---

## Example Demo Workflow

### Start Cluster

```powershell
.\start_all.ps1
```

### Observe

* Transaction Replication
* Heartbeat Messages
* State Synchronization

### Observe Byzantine Attacks

```text
BYZANTINE ATTACK DETECTED
```

### Observe Node Failures

```text
Stopping node3
```

### Observe Recovery

```text
NEW LEADER ELECTED
```

### Observe Continued Operation

Transactions continue committing even after failures.

---

## Concepts Demonstrated

This project demonstrates:

* Distributed Systems
* Consensus Protocols
* State Machine Replication
* Leader Election
* Fault Tolerance
* Byzantine Fault Handling
* Replication
* Chaos Engineering
* Distributed Monitoring
* Cryptographic Validation

---

## Future Improvements

* Full Raft Consensus
* RequestVote RPC
* AppendEntries RPC
* Persistent Log Recovery
* Log Replay
* Snapshotting
* Full PBFT Prepare Phase
* Full PBFT Commit Phase
* Prometheus Metrics
* Grafana Integration
* Kubernetes Deployment

---

## Author

Shresht V G

Fundamentals of Distributed Systems Assignment
