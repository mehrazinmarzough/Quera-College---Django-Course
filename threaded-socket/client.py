# client.py
import socket


def main():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect(("127.0.0.1", 5000))
    print("Connected to server. Type your message (QUIT to shut down server):")

    while True:
        message = input(">>> ")
        client.sendall(message.encode())
        if message == "QUIT":
            print("Shutdown signal sent.")
            break
        response = client.recv(1024)
        print(f"Server: {response.decode()}")

    client.close()


if __name__ == "__main__":
    main()
