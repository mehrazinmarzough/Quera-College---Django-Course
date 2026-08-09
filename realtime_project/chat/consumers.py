import json
from channels.generic.websocket import WebsocketConsumer


class EchoConsumer(WebsocketConsumer):
    def connect(self):
        self.accept()
        self.send(text_data=json.dumps({
            "message": "Connection established"
        }))

    def receive(self, text_data):
        data = json.loads(text_data)
        message = data.get("message", "")
        self.send(text_data=json.dumps({
            "message": f"Echo: {message}"
        }))

    def disconnect(self, close_code):
        pass
