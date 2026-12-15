from flask import Blueprint, jsonify, request

from user_app.extensions import limiter
from user_app.services.auth_service import login, register

auth_bp = Blueprint("auth", __name__)


@limiter.limit("5 per minute")
@auth_bp.post("/register")
def register_user():
    data = request.get_json(silent=True) or {}

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    if not username or not email or not password:
        return jsonify({"error": "username, email, and password are required"}), 400

    result = register(username, email, password)
    if result is None:
        return jsonify({"error": "User already exists"}), 400

    return jsonify(result), 201


@limiter.limit("5 per minute")
@auth_bp.post("/login")
def login_route():
    data = request.get_json(silent=True) or {}

    username = data.get("username")
    password = data.get("password")

    missing_fields = []
    if not username:
        missing_fields.append("username")
    if not password:
        missing_fields.append("password")

    if missing_fields:
        return jsonify({
            "error": "Missing required fields",
            "fields": missing_fields,
        }), 400

    result = login(username, password)
    if result is None:
        return jsonify({"error": "bad credentials"}), 401
    if result.get("locked"):
        return jsonify(result), 423

    return jsonify(result), 200
