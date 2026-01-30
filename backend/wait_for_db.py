import socket
import time
import os

host = os.environ.get("SQL_HOST", "db")
port = int(os.environ.get("SQL_PORT", 5432))

print(f"Waiting for database at {host}:{port}...")

while True:
    try:
        with socket.create_connection((host, port), timeout=1):
            break
    except OSError:
        time.sleep(1)

print("Database available!")
