from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class TrafficLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    source_ip = db.Column(db.String(50), index=True)
    target_url = db.Column(db.String(255))
    http_method = db.Column(db.String(10))
    status_code = db.Column(db.Integer)
    user_agent = db.Column(db.Text)
    threat_score = db.Column(db.Integer, default=0)

class Alert(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ip = db.Column(db.String(50), index=True)
    message = db.Column(db.Text)
    severity = db.Column(db.String(20), default="medium")
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class UserEmail(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
