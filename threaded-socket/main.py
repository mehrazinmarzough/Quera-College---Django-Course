# main.py

import socket
import threading


def handle_client(client_socket, buffer_size, shutdown_flag):
    """
    Handle a single client connection.
    Echo back all messages until client disconnects or sends QUIT.
    
    Args:
        client_socket: The connected client socket
        buffer_size: Maximum bytes to receive at once
        shutdown_flag: A list with one boolean element [False] that will be set to [True] on QUIT
    """
    try:
        while True:
            data = client_socket.recv(buffer_size)
            if not data:
                break
            if data == b"QUIT":
                shutdown_flag[0] = True
                break
            client_socket.sendall(data)
    finally:
        client_socket.close()


def run_echo_server(host="127.0.0.1", port=5000, buffer_size=1024):
    """
    Start a multithreaded TCP echo server that:

    - binds to (host, port)
    - accepts multiple clients concurrently using threads
    - echoes back every message from each client
    - shuts down gracefully when a client sends b"QUIT"
    - closes cleanly when a client disconnects

    Args:
        host: IP address or hostname to bind to
        port: Port number to listen on
        buffer_size: Maximum bytes to receive from client at once

    Returns:
        None
    """
    # 1. Create a shutdown flag (e.g., shutdown_flag = [False])
    shutdown_flag = [False]

    # 2. Create server socket with SO_REUSEADDR
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    # 3. Bind and listen
    server.bind((host, port))
    server.listen()

    print(f"Server is listening on {host}:{port}...")

    # 4. Loop: accept clients, create daemon threads with handle_client
    try:
        server.settimeout(1.0)

        while not shutdown_flag[0]:
            try:
                client_socket, client_address = server.accept()
            except socket.timeout:
                continue

            thread = threading.Thread(
                target=handle_client,
                args=(client_socket, buffer_size, shutdown_flag),
                daemon=True,
            )
            thread.start()

            # 5. Check shutdown_flag after each accept
            if shutdown_flag[0]:
                break

    finally:
        # 6. Close server socket when done
        server.close()
        print("Server shut down.")
