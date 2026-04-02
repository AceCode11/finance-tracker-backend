from flask import Blueprint, jsonify
from app.services.admin_service import AdminService
from app.utils.auth_decorator import token_required

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/pending-users', methods=['GET'])
@token_required(roles=['Admin'])
def get_pending_users(current_user):
    result = AdminService.get_pending_users()
    status_code = result.pop('status')
    return jsonify(result), status_code
    
@admin_bp.route('/approve/<int:user_id>', methods=['PUT'])
@token_required(roles=['Admin'])
def approve_user(current_user, user_id):
    result = AdminService.approve_user(user_id)
    status_code = result.pop('status')
    return jsonify(result), status_code
