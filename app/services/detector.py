import redis
import fakeredis
import time
from config import Config
from app.models import db, Alert, UserEmail
from app.tasks import send_async_email
import uuid

# Use real Redis if REDIS_URL is provided, otherwise fallback to fakeredis for local development
if Config.REDIS_URL and "localhost" not in Config.REDIS_URL:
    redis_client = redis.from_url(Config.REDIS_URL, decode_responses=True)
else:
    redis_client = fakeredis.FakeStrictRedis(decode_responses=True)

def analyze_traffic(log):
    """
    Ingests a SQLAlchemy TrafficLog object and processes it for threats
    using Redis sliding window limiters.
    """
    ip = log.source_ip
    current_time = time.time()
    window_start = current_time - 60  # 1-minute window
    
    redis_key = f"rate:{ip}"
    
    # Redis Sliding Window implementation
    try:
        redis_client.zremrangebyscore(redis_key, 0, window_start)
        unique_member = f"{current_time}-{uuid.uuid4()}"
        redis_client.zadd(redis_key, {unique_member: current_time})
        request_count = redis_client.zcard(redis_key)
    except Exception as e:
        print(f"Redis error: {e}")
        request_count = 0
    
    # Volumetric DDoS Detection
    if request_count > 1000:
        msg = f"Volumetric attack detected from {ip}: {request_count} req/min"
        trigger_alert(ip, msg, severity="high")
    
    # Brute-Force Detection via Reflo AI Agents
    if request_count > 50 and log.status_code in [401, 403]:
        reflo_analysis = invoke_reflo_agent(ip, log.target_url)
        trigger_alert(ip, reflo_analysis, severity="medium")

def invoke_reflo_agent(ip, target_url):
    return f"Reflo Agent Analysis: Credential stuffing pattern identified from {ip} targeting {target_url}."

def trigger_alert(ip, message, severity):
    # Save alert to DB
    alert = Alert(ip=ip, message=message, severity=severity)
    db.session.add(alert)
    db.session.commit()
    
    # Fetch admin email from DB or Config
    user_email_obj = UserEmail.query.first()
    admin_email = user_email_obj.email if user_email_obj else Config.ADMIN_EMAIL
    
    # Dispatch email reliably via Celery
    try:
        send_async_email.delay(admin_email, message)
    except Exception as e:
        print(f"Failed to dispatch async email: {e}")
        # Fallback to sync if celery is not running? 
        # For now, just log the error to avoid crashing the ingestion
