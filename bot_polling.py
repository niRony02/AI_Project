import logging
import os
from dotenv import load_dotenv

from bot_handlers import build_application

# Load environment variables
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

logger = logging.getLogger(__name__)


def main() -> None:
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN is not set in environment variables.")
        print("❌ ত্রুটি: BOT_TOKEN পাওয়া যায়নি। .env ফাইল চেক করুন।")
        return

    application = build_application(BOT_TOKEN)
    logger.info("MetroMate started in polling mode.")
    print("🚀 MetroMate চালু হয়েছে! Ctrl+C চাপলে বন্ধ হবে।")
    application.run_polling(poll_interval=3)


if __name__ == '__main__':
    main()
