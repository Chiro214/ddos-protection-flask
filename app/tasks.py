from celery import Celery
from config import Config
import smtplib
from email.mime.text import MIMEText
import logging

celery = Celery('app', broker=Config.CELERY_BROKER_URL)

@celery.task(name='app.tasks.send_async_email')
def send_async_email(receiver_email, message):
    if not Config.SENDER_EMAIL or not Config.SENDER_PASSWORD:
        logging.warning("SENDER_EMAIL or SENDER_PASSWORD not set. Email alert suppressed.")
        logging.info(f"WOULD SEND TO {receiver_email}: {message}")
        return

    try:
        msg = MIMEText(message)
        msg["Subject"] = "🚨 CloudSentinel Alert: Threat Detected"
        msg["From"] = Config.SENDER_EMAIL
        msg["To"] = receiver_email

        with smtplib.SMTP(Config.SMTP_SERVER, Config.SMTP_PORT) as server:
            server.starttls()
            server.login(Config.SENDER_EMAIL, Config.SENDER_PASSWORD)
            server.send_message(msg)
        logging.info(f"Async email successfully sent to {receiver_email}")
    except Exception as e:
        logging.error(f"Failed sending alert email via Celery: {str(e)}")
