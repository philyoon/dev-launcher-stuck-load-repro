# A server that accepts TCP connections and never sends a response,
# like a dev server address that is still reachable but has stopped answering.
import socket
import sys

port = int(sys.argv[1]) if len(sys.argv) > 1 else 8197
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("0.0.0.0", port))
server.listen(16)
print(f"Accepting connections on port {port} and never answering", flush=True)
held = []
while True:
    conn, addr = server.accept()
    print(f"connection from {addr[0]}:{addr[1]}", flush=True)
    held.append(conn)
