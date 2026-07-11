from flask import Blueprint, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user

from app.services.auth_service import register_user, authenticate_user
from app.utils.validators import ValidationError

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.errorhandler(ValidationError)
def handle_validation_error(err):
    return jsonify({"error": err.message, "field": err.field}), 400


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    user = register_user(data)
    login_user(user)
    return jsonify({"message": "Account created successfully.", "user": user.to_dict()}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    user = authenticate_user(data)
    login_user(user, remember=bool(data.get("remember")))
    return jsonify({"message": "Logged in successfully.", "user": user.to_dict()})


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return jsonify({"message": "Logged out successfully."})


@auth_bp.route("/me", methods=["GET"])
@login_required
def me():
    return jsonify({"user": current_user.to_dict()})


# Simple page-serving fallback used by Flask-Login's login_view redirect target
@auth_bp.route("/login-page", methods=["GET"])
def login_page():
    return jsonify({"error": "Authentication required."}), 401
