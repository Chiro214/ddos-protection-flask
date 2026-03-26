from flask import Blueprint, jsonify, request, current_app
from app.models import db, Alert, TrafficLog
from sqlalchemy import desc

bp = Blueprint('dashboard', __name__)

@bp.before_request
def require_auth():
    # TEMPORARILY DISABLED FOR LOCAL PREVIEW DEBUGGING
    return None
    # auth_key = request.headers.get("X-API-KEY")

@bp.route('/metrics', methods=['GET'])
def get_metrics():
    try:
        recent_alerts = Alert.query.order_by(desc(Alert.timestamp)).limit(20).all()
        recent_logs = TrafficLog.query.order_by(desc(TrafficLog.timestamp)).limit(50).all()
        
        return jsonify({
            "alerts": [
                {"id": a.id, "ip": a.ip, "message": a.message, "severity": a.severity, "time": a.timestamp.isoformat() + "Z"}
                for a in recent_alerts
            ],
            "logs": [
                {"id": l.id, "ip": l.source_ip, "path": l.target_url, "status": l.status_code, "threat_score": l.threat_score, "time": l.timestamp.isoformat() + "Z"}
                for l in recent_logs
            ]
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@bp.route('/traffic', methods=['GET'])
def get_legacy_traffic():
    """Bridge for the original dashboard.html to fetch real metrics from PostgreSQL/SQLite."""
    try:
        from sqlalchemy import func
        # Summarize last 5 minutes of requests per IP
        results = db.session.query(TrafficLog.source_ip, func.count(TrafficLog.id))\
            .group_by(TrafficLog.source_ip).all()
        
        requests = {r[0]: r[1] for r in results}
        
        # Get last 5 alerts
        alerts_db = Alert.query.order_by(desc(Alert.timestamp)).limit(5).all()
        alerts = [{"ip": a.ip, "message": a.message, "timestamp": a.timestamp.strftime('%Y-%m-%d %H:%M:%S')} for a in alerts_db]
        
        return jsonify({
            "requests": requests,
            "alerts": alerts
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500
