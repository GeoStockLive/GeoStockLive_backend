import os
from dotenv import load_dotenv

load_dotenv()

# Kafka Settings
KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")
INPUT_TOPIC = "trading_signals"

# Notification Settings
# Email (SMTP)
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")

# Telegram
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

# Trigger Thresholds
RISK_THRESHOLD = 0.7
SIGNAL_CONFIDENCE_THRESHOLD = 0.75
MIN_SIGNALS_FOR_ALERT = 2
