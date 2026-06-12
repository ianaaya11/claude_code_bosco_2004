"""Bosco 2004 — welfare platform for Bosco Alumni, year group 2004.

Application factory: wires the database, login manager, and blueprints.
"""

from flask import Flask
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message_category = "warning"


def create_app(config_object="config.Config"):
    app = Flask(__name__)
    app.config.from_object(config_object)

    # Ensure the uploads directory exists.
    app.config["UPLOAD_FOLDER"].mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)

    from .models import Member

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(Member, int(user_id))

    # Blueprints
    from .auth import auth_bp
    from .main import main_bp
    from .profiles import profiles_bp
    from .welfare import welfare_bp
    from .payments import payments_bp
    from .activities import activities_bp
    from .admin import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(profiles_bp)
    app.register_blueprint(welfare_bp)
    app.register_blueprint(payments_bp)
    app.register_blueprint(activities_bp)
    app.register_blueprint(admin_bp)

    # Make a few helpers available in every template.
    @app.context_processor
    def inject_globals():
        return {
            "PAYSTACK_PUBLIC_KEY": app.config.get("PAYSTACK_PUBLIC_KEY", ""),
            "PAYSTACK_CURRENCY": app.config.get("PAYSTACK_CURRENCY", "GHS"),
            "PAYSTACK_ENABLED": bool(app.config.get("PAYSTACK_SECRET_KEY")),
        }

    return app
