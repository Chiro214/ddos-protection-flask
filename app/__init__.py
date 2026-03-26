from flask import Flask
from config import Config
from app.models import db

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)

    # Register blueprints safely here
    from app.api.ingest import bp as api_bp
    app.register_blueprint(api_bp, url_prefix='/api')
    
    from app.api.dashboard import bp as dashboard_bp
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')

    from app.frontend import bp as frontend_bp
    app.register_blueprint(frontend_bp)

    @app.errorhandler(Exception)
    def handle_exception(e):
        import traceback
        error_msg = traceback.format_exc()
        print(error_msg)
        import sys; sys.stdout.flush()
        return {"error": str(e), "traceback": error_msg}, 500

    return app
