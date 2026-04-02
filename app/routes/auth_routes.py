from flask import Blueprint, request, jsonify
from app.services.auth_service import AuthService
from app.utils.auth_decorator import token_required

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Authenticate user and return JWT token
    """
    data = request.get_json()
    result = AuthService.login(data)
    
    status_code = result.pop('status')
    return jsonify(result), status_code
    
@auth_bp.route('/signup', methods=['POST'])
def signup():
    """
    Register a new user
    """
    data = request.get_json()
    result = AuthService.signup(data)
    
    status_code = result.pop('status')
    return jsonify(result), status_code

@auth_bp.route('/change-password', methods=['PUT'])
@token_required()
def change_password(current_user):
    """
    Change password for authenticated user
    """
    data = request.get_json()
    result = AuthService.change_password(current_user.id, data)
    
    status_code = result.pop('status')
    return jsonify(result), status_code
