# Resilient State Machine Replication using Raft & PBFT Concepts

## Overview

This project demonstrates a Dockerized distributed consensus system capable of tolerating both crash faults and Byzantine faults using Python-based distributed nodes.

The system implements:

* Raft-inspired Leader Election
* Quorum-based Consensus
* State Machine Replication
* Log Replication
* Heartbeat Monitoring
* Automatic Failover Recovery
* Byzantine Fault Detection
* Dockerized Multi-node Deployment
* Chaos Testing

The goal is to maintain consistent replicated state across all nodes even during node failures or malicious message injection.

---

# Project Architecture

```text
                     CLIENT
                        |
                        v

                +---------------+
                |    LEADER     |
                +---------------+
                  /     |      \

                 /      |       \

                v       v        v

            FOLLOWER FOLLOWER FOLLOWER

                     ^
                     |
               ADVERSARY
```

---

# Project Structure

```text
DistributedSystem/

├── node.py
├── client.py
├── adversary.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── chaos.ps1
│
└── logs/
    ├── cluster.log
    └── cluster_state.json
```

---

# Technologies Used

* Python 3.10
* Docker
* TCP Socket Programming
* Multithreading

---

# How to Run

## Step 1: Build and Start the Cluster

Open PowerShell:

```powershell
docker compose down -v
docker compose build --no-cache
docker compose up
```

Expected:

```text
NODE 1 -> Leader
NODE 2 -> Follower
NODE 3 -> Follower
NODE 4 -> Follower
```

---

## Step 2: Start Client

Open another PowerShell window:

```powershell
python client.py
```

Example Output:

```text
Sent: {'sender': 'Alice', 'receiver': 'Bob', 'amount': 56}
Sent: {'sender': 'Alice', 'receiver': 'Bob', 'amount': 90}
```

---

## Step 3: Monitor Logs

Open another PowerShell window:

```powershell
Get-Content .\logs\cluster.log -Wait
```

This displays all cluster activity in real time.

---

## Step 4: Run Byzantine Attacker

Open another PowerShell window:

```powershell
python adversary.py
```

Expected:

```text
Injected Byzantine message
```

Cluster logs:

```text
BYZANTINE ATTACK DETECTED
MESSAGE REJECTED
```

---

## Step 5: Simulate Leader Failure

Open another PowerShell window:

```powershell
docker stop node1
```

Expected:

```text
LEADER TIMEOUT DETECTED
NEW LEADER ELECTED -> NODE 2
```

---

## Step 6: Recover Failed Node

```powershell
docker start node1
```

Node rejoins the cluster as a follower.

---

# How the System Works

---

# 1. State Machine Replication

State Machine Replication is the core concept behind the project.

Every node maintains an identical copy of the system state.

Example:

```json
[
    {
        "sender":"Alice",
        "receiver":"Bob",
        "amount":50
    }
]
```

The state is stored in:

```python
state_machine = []
```

Whenever a transaction commits:

```python
state_machine.append(tx)
```

All healthy nodes eventually contain the same state.

---

# 2. Leader-Follower Architecture

The cluster uses a leader-follower architecture.

Initially:

```text
Node1 -> Leader
Node2 -> Follower
Node3 -> Follower
Node4 -> Follower
```

The leader is responsible for:

* Receiving client requests
* Replicating transactions
* Coordinating consensus

Followers:

* Store replicated logs
* Acknowledge transactions
* Monitor leader health

---

# 3. Heartbeats

The leader periodically sends heartbeat messages.

Code:

```python
send_heartbeats()
```

Message:

```json
{
    "type":"heartbeat",
    "leader":1
}
```

Purpose:

* Inform followers that the leader is alive
* Prevent unnecessary elections

Heartbeat interval:

```python
HEARTBEAT_INTERVAL = 2
```

seconds.

---

# 4. Failure Detection

Followers track the last heartbeat received.

Code:

```python
last_heartbeat = time.time()
```

If no heartbeat is received within:

```python
HEARTBEAT_TIMEOUT = 8
```

seconds, the leader is considered failed.

Code:

```python
monitor_leader()
```

---

# 5. Leader Election

When the leader fails:

```text
Node1 crashes
```

followers begin an election.

Code:

```python
start_election()
```

The algorithm finds all active nodes and selects a new leader.

Example:

```text
Alive Nodes:
Node2
Node3
Node4
```

Result:

```text
NEW LEADER ELECTED -> NODE 2
```

This is inspired by Raft leader election.

---

# 6. Log Replication

The leader does not commit transactions immediately.

Instead, it first replicates them to followers.

Code:

```python
replicate_transaction()
```

Transaction:

```json
{
    "id":"TX123",
    "tx":{
        "sender":"Alice",
        "receiver":"Bob",
        "amount":50
    }
}
```

Sent using:

```json
{
    "type":"append_entries",
    "entry":entry
}
```

Followers store:

```python
log_entries.append(entry)
```

This creates a replicated transaction log.

---

# 7. Consensus

The leader must obtain acknowledgements before committing.

Followers reply:

```text
ACK
```

Leader counts votes:

```python
votes += 1
```

Example:

```text
Leader = 1 Vote
Node2 = ACK
Node3 = ACK
Node4 = ACK
```

Total:

```text
4 Votes
```

---

# 8. Quorum-Based Commit

The transaction is committed only if a majority agrees.

Code:

```python
if votes >= 3:
```

For a 4-node cluster:

```text
Majority = 3
```

This ensures consistency even if some nodes fail.

---

# 9. Commit Phase

After quorum is reached:

```python
state_machine.append(tx)
```

Transaction becomes permanent.

Log:

```text
COMMITTED TX
```

---

# 10. Byzantine Fault Detection

A malicious node may attempt to inject fake transactions.

Example:

```json
{
    "id":"HACK"
}
```

Detection:

```python
if entry["id"] == "HACK":
```

Result:

```text
BYZANTINE ATTACK DETECTED
MESSAGE REJECTED
```

This demonstrates PBFT-inspired Byzantine fault handling.

---

## Security & Cryptographic Validation

To demonstrate Byzantine fault tolerance concepts, the project includes RSA-based digital signatures.

Digital signatures ensure that messages:

* Are sent by a trusted node
* Have not been modified in transit
* Can be verified by other nodes
* Cannot be forged by malicious participants

---

### RSA Key Generation

Each node generates an RSA key pair:

```python
private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048
)

public_key = private_key.public_key()
```

The key pair consists of:

| Key         | Purpose                                  |
| ----------- | ---------------------------------------- |
| Private Key | Used to sign messages                    |
| Public Key  | Used by other nodes to verify signatures |

---

### Message Signing

Before sending a transaction, a node can create a digital signature:

```python
signature = private_key.sign(
    message.encode(),
    padding.PKCS1v15(),
    hashes.SHA256()
)
```

Process:

```text
Message
   ↓
SHA256 Hash
   ↓
Sign Using Private Key
   ↓
Digital Signature
```

Example:

```python
signature = sign("Alice->Bob:50")
```

---

### Signature Verification

Receiving nodes verify the signature using the sender's public key:

```python
public_key.verify(
    signature,
    message.encode(),
    padding.PKCS1v15(),
    hashes.SHA256()
)
```

Process:

```text
Received Message
        ↓
Compute SHA256 Hash
        ↓
Verify Using Public Key
        ↓
Valid or Invalid
```

---

### Byzantine Attack Protection

Without signatures:

```text
Attacker → Fake Transaction
```

Example:

```json
{
  "sender": "HACKER",
  "receiver": "EVIL",
  "amount": 9999999
}
```

A node may incorrectly accept the transaction.

With digital signatures:

```text
Attacker
   ↓
Cannot generate valid signature
   ↓
Verification Fails
   ↓
Transaction Rejected
```

Expected logs:

```text
BYZANTINE ATTACK DETECTED
INVALID SIGNATURE
MESSAGE REJECTED
```

---

### Security Benefits

This mechanism provides:

* Authentication
* Integrity
* Non-repudiation
* Byzantine fault resistance

---

### Relation to Real Systems

Digital signatures are widely used in:

* PBFT-based systems
* Blockchain networks
* TLS/SSL certificates
* Secure distributed databases
* Kubernetes control plane communications

---

### Educational Value

While this project implements a simplified validation model, it demonstrates the fundamental concept used in Byzantine Fault Tolerant distributed systems:

> Nodes only accept messages that can be cryptographically verified, preventing malicious participants from corrupting the replicated state machine.

```

# 11. Docker Networking

Each node runs inside an isolated Docker container.

Containers:

```text
node1
node2
node3
node4
```

Communication:

```python
PEERS = {
    1: ("node1",5001),
    2: ("node2",5002),
    3: ("node3",5003),
    4: ("node4",5004)
}
```

Docker automatically resolves container names to IP addresses.

---

# 12. Chaos Testing

Leader failure is simulated using:

```powershell
docker stop node1
```

Recovery:

```powershell
docker start node1
```

Purpose:

* Validate failover recovery
* Validate leader election
* Validate fault tolerance

---

# Sample Transaction Flow

## Client Sends Transaction

```text
Alice -> Bob : ₹50
```

---

## Leader Proposes Transaction

```text
PROPOSING TX
```

---

## Followers Replicate Log

```text
RECEIVED LOG
```

---

## Followers Send ACK

```text
ACK FROM NODE 2
ACK FROM NODE 3
ACK FROM NODE 4
```

---

## Quorum Achieved

```text
Votes = 4
Majority = 3
```

---

## Transaction Committed

```text
COMMITTED TX
```

---

# Fault Tolerance Demonstration

## Normal Operation

```text
Node1 -> Leader
Node2 -> Follower
Node3 -> Follower
Node4 -> Follower
```

---

## Leader Failure

```powershell
docker stop node1
```

Logs:

```text
LEADER TIMEOUT DETECTED
NEW LEADER ELECTED -> NODE 2
```

---

## Continued Processing

Transactions continue through the new leader.

The cluster remains operational.

---

# Algorithms Used

## Raft-Inspired Leader Election

Used for:

* Heartbeat monitoring
* Leader election
* Failover recovery

Functions:

```python
send_heartbeats()
monitor_leader()
start_election()
```

---

## Quorum-Based Consensus

Used for transaction commits.

Function:

```python
replicate_transaction()
```

Rule:

```python
if votes >= 3
```

---

## State Machine Replication

Used for maintaining identical state across nodes.

Function:

```python
state_machine.append(tx)
```

---

## Log Replication

Used for synchronizing transactions.

Function:

```python
append_entries
```

---

## PBFT-Inspired Byzantine Detection

Used for malicious transaction rejection.

Code:

```python
if entry["id"] == "HACK"
```

---

# Conclusion

This project demonstrates a distributed replicated state machine capable of maintaining consistency and availability during leader failures and malicious message injection.

The system combines:

* Raft-inspired leader election
* Quorum-based consensus
* State machine replication
* Log replication
* Byzantine fault detection

to provide a resilient distributed consensus platform suitable for studying distributed systems concepts.
