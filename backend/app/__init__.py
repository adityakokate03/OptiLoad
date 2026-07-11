import os
from flask import Flask, jsonify, send_from_directory
from flask_login import LoginManager

from app.config import config_by_name
from app.extensions import db, login_manager
from app.utils.logger import setup_logger


def create_app(env=None):
    env = env or os.environ.get("FLASK_ENV", "development")

    frontend_dir = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "..", "frontend")
    )

    app = Flask(
        __name__,
        static_folder=frontend_dir,
        static_url_path="",
    )
    app.config.from_object(config_by_name.get(env, config_by_name["development"]))

    db.init_app(app)
    login_manager.init_app(app)

    from app.models.user import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @login_manager.unauthorized_handler
    def unauthorized():
        return jsonify({"error": "Authentication required."}), 401

    logger = setup_logger(app)

    from app.routes.auth_routes import auth_bp
    from app.routes.container_routes import container_bp
    from app.routes.carton_routes import carton_bp
    from app.routes.optimization_routes import optimize_bp
    from app.routes.admin_routes import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(container_bp)
    app.register_blueprint(carton_bp)
    app.register_blueprint(optimize_bp)
    app.register_blueprint(admin_bp)

    @app.errorhandler(404)
    def not_found(e):
        # Let API 404s stay JSON, but serve index.html for frontend client-side routes
        from flask import request
        if request.path.startswith("/api/"):
            return jsonify({"error": "Not found."}), 404
        return send_from_directory(frontend_dir, "index.html")

    @app.errorhandler(500)
    def server_error(e):
        logger.exception("Unhandled server error")
        return jsonify({"error": "Something went wrong on our end. Please try again."}), 500

    @app.route("/health")
    def health():
        return jsonify({"status": "ok"})

    return app
