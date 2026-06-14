import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
KLING_ACCESS_KEY = os.getenv("KLING_ACCESS_KEY")
KLING_SECRET_KEY = os.getenv("KLING_SECRET_KEY")

# Railway otomatis set PORT
PORT = int(os.getenv("PORT", 8080))

# URL publik Railway (isi setelah deploy)
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "")  # contoh: https://yourapp.up.railway.app
