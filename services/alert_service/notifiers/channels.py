import logging

logger = logging.getLogger(__name__)

def send_email_alert(alert: dict):
    """
    Sends an email notification. 
    Production: Use smtplib or SendGrid.
    """
    # Mock for testing
    logger.info(f"📧 EMAIL SENT [{alert['risk']}]: {alert['title']}")
    logger.info(f"Content: {alert['message']}")

def send_telegram_alert(alert: dict):
    """
    Sends a telegram message using Bot API.
    Production: Use 'python-telegram-bot' or requests to API endpoint.
    """
    # Mock for testing
    logger.info(f"📱 TELEGRAM SENT: {alert['title']} -> {alert['message'][:50]}...")

def send_websocket_alert(alert: dict):
    """
    Sends a real-time update to the frontend via WebSockets.
    Production: Use FastAPI WebSockets or socket.io.
    """
    # Mock for testing
    logger.info(f"🌐 WEBSOCKET PUSH: {alert}")
