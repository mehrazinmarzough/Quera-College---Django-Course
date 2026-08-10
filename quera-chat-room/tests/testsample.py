import unittest
import asyncio
from django.conf import settings
from channels.testing import WebsocketCommunicator
from config.asgi import application

class TestSettings(unittest.TestCase):
    """
    گروه اول: تست‌های مربوط به تنظیمات پروژه
    """
    def test_apps_configured(self):
        self.assertIn('daphne', settings.INSTALLED_APPS, "اپلیکیشن daphne به INSTALLED_APPS اضافه نشده است.")
        self.assertIn('channels', settings.INSTALLED_APPS, "اپلیکیشن channels به INSTALLED_APPS اضافه نشده است.")

    def test_asgi_application_configured(self):
        self.assertTrue(hasattr(settings, 'ASGI_APPLICATION'), "متغیر ASGI_APPLICATION در settings.py تعریف نشده است.")
        self.assertEqual(settings.ASGI_APPLICATION, 'config.asgi.application', "مقدار ASGI_APPLICATION صحیح نیست.")

    def test_channel_layers_configured(self):
        self.assertTrue(hasattr(settings, 'CHANNEL_LAYERS'), "تنظیمات CHANNEL_LAYERS در settings.py وجود ندارد.")
        self.assertIn('default', settings.CHANNEL_LAYERS, "تنظیمات default برای CHANNEL_LAYERS تعریف نشده است.")
        backend = settings.CHANNEL_LAYERS['default'].get('BACKEND', '')
        self.assertIn('InMemoryChannelLayer', backend, "نوع بک‌اند CHANNEL_LAYERS باید InMemoryChannelLayer باشد.")

class TestWebSocketConnection(unittest.IsolatedAsyncioTestCase):
    """
    گروه دوم: تست‌های مربوط به اتصال WebSocket و ساختار پیام
    """
    async def test_can_connect_to_websocket(self):
        """
        آیا یک کلاینت می‌تواند به چت‌روم متصل شود؟
        (بررسی صحت asgi.py و routing.py)
        """
        communicator = WebsocketCommunicator(application, "ws/chat/sample_room/")
        connected, _ = await communicator.connect()
        self.assertTrue(connected, "اتصال اولیه WebSocket برقرار نشد. فایل‌های asgi.py و routing.py را بررسی کنید.")
        
        if connected:
            await communicator.disconnect()

    async def test_receive_message_with_username(self):
        """
        آیا کلاینت پیام ارسال شده را به همراه نام کاربری دریافت می‌کند؟
        """
        communicator = WebsocketCommunicator(application, "/ws/chat/sample_room/")
        connected, _ = await communicator.connect()
        self.assertTrue(connected)
        
        await communicator.send_json_to({"message": "تست ارسال پیام"})
        response = await communicator.receive_json_from()
        
        self.assertIn("message", response, "پاسخ بازگشتی از Consumer باید دارای کلید message باشد.")
        self.assertIn("username", response, "پاسخ بازگشتی از Consumer باید دارای کلید username باشد (اطلاعات را از scope استخراج کنید).")
        
        await communicator.disconnect()

if __name__ == '__main__':
    unittest.main()
