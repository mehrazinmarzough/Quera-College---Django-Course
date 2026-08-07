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
    # TODO: Implement the server logic here
    # 1. Create a shutdown flag (e.g., shutdown_flag = [False])
    # 2. Create server socket with SO_REUSEADDR
    # 3. Bind and listen
    # 4. Loop: accept clients, create daemon threads with handle_client
    # 5. Check shutdown_flag after each accept
    # 6. Close server socket when done
    pass
