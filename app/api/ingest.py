from flask import Blueprint, request, jsonify, current_app
from app.models import db, TrafficLog

bp = Blueprint('api', __name__)

@bp.route('/ingest', methods=['POST'])
def ingest_logs():
    # Bypassing auth check for debugging
    try:
        data = request.json
        print(f"Received {len(data) if data else 0} logs for ingestion")
        print(f"Received {len(data) if data else 0} logs for ingestion")
        import sys; sys.stdout.flush()
        
        if not data or not isinstance(data, list):
            return jsonify({"error": "Invalid format, expected JSON array of logs"}), 400

        logs_to_insert = []
        for log in data:
            t_log = TrafficLog(
                source_ip=log.get("source_ip"),
                target_url=log.get("target_url"),
                http_method=log.get("http_method", "GET"),
                status_code=log.get("status_code", 200),
                user_agent=log.get("user_agent", ""),
                threat_score=log.get("threat_score", 0)
            )
            logs_to_insert.append(t_log)

        db.session.bulk_save_objects(logs_to_insert)
        db.session.commit()
        
        # Analyze each log for potential threats
        from app.services.detector import analyze_traffic
        for t_log in logs_to_insert:
            analyze_traffic(t_log)

        return jsonify({"status": "Success", "inserted": len(logs_to_insert)}), 200
    except Exception as e:
        import traceback
        error_msg = traceback.format_exc()
        print(error_msg)
        import sys; sys.stdout.flush()
        return jsonify({"error": str(e), "traceback": error_msg}), 500
