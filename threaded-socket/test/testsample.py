import socket
import threading
import time
import unittest

from main import run_echo_server


def find_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class EchoServerSampleTests(unittest.TestCase):

    def start_server(self, host, port, buffer_size=1024):
        thread = threading.Thread(
            target=run_echo_server,
            kwargs={"host": host, "port": port, "buffer_size": buffer_size},
            daemon=True,
        )
        thread.start()
        time.sleep(0.3)
        return thread

    def make_client(self, host, port):
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.settimeout(2)
        client.connect((host, port))
        return client

    def test_echoes_simple_message(self):
        host, port = "127.0.0.1", find_free_port()
        server = self.start_server(host, port)

        client = self.make_client(host, port)
        client.sendall(b"hello")
        self.assertEqual(client.recv(4096), b"hello")

        client.sendall(b"QUIT")
        client.close()
        server.join(timeout=3)

    def test_quit_shuts_down_server(self):
        host, port = "127.0.0.1", find_free_port()
        server = self.start_server(host, port)

        client = self.make_client(host, port)
        client.sendall(b"QUIT")
        client.close()

        server.join(timeout=3)
        self.assertFalse(server.is_alive())
