import socket
import json
import random
import time

while True:
    tx = {"sender": "Alice", "receiver": "Bob", "amount": random.randint(1, 100)}
    try:
        s = socket.socket()
        s.connect(("localhost", 5001))
        s.send(json.dumps({"type": "client_request", "tx": tx}).encode())
        s.close()
        print("Sent:", tx)
    except Exception as e:
        print(e)
    time.sleep(5)
