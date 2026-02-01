from flask import Blueprint, request, jsonify
from services.auth_service import register_user, login_user

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({"msg": "Логин и пароль обязательны"}), 400
    
    user, msg = register_user(username, password)
    if user:
        return jsonify({"msg": msg}), 201
    return jsonify({"msg": msg}), 400

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    tokens, msg = login_user(username, password)
    if tokens:
        return jsonify(tokens), 200
    return jsonify({"msg": msg}), 401

@auth_bp.route('/verify', methods=['POST'])
def verify_token():
    from flask_jwt_extended import jwt_required, get_jwt_identity
    
    @jwt_required()
    def verify():
        user_id = get_jwt_identity()
        return jsonify({"user_id": user_id, "valid": True}), 200
    
    return verify()

@auth_bp.route('/test', methods=['GET'])
def test():
    return jsonify({"msg": "Auth service is working"})