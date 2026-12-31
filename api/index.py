import asyncio
import json
import logging
import os
from http.server import BaseHTTPRequestHandler
from telegram import Update

from bot_handlers import build_application

# Setup logging
logger = logging.getLogger(__name__)


# Vercel entry point
class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            update_data = json.loads(post_data.decode('utf-8'))

            async def process():
                bot_token = os.getenv("BOT_TOKEN")
                if not bot_token:
                    logger.error("BOT_TOKEN is not set in environment variables.")
                    return

                app = build_application(bot_token)
                async with app:
                    update = Update.de_json(update_data, app.bot)
                    await app.process_update(update)

            asyncio.run(process())

            self.send_response(200)
            self.send_header('Content-type', 'text/plain')
            self.end_headers()
            self.wfile.write(b"OK")
        except Exception:
            logger.exception("Error handling POST request")
            self.send_response(500)
            self.send_header('Content-type', 'text/plain')
            self.end_headers()
            self.wfile.write(b"Internal server error")

    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/plain')
        self.end_headers()
        self.wfile.write(b"Bot is running")
