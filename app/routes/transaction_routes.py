from flask import Blueprint, request, jsonify, make_response
from app.services.transaction_service import TransactionService
from app.utils.auth_decorator import token_required

transaction_bp = Blueprint('transaction', __name__)

@transaction_bp.route('/', methods=['POST'])
@token_required()
def create_transaction(current_user):
    data = request.get_json()
    result = TransactionService.create_transaction(current_user.id, data)
    status_code = result.pop('status')
    return jsonify(result), status_code

@transaction_bp.route('/<int:transaction_id>', methods=['PUT'])
@token_required(roles=['Admin', 'Analyst', 'Viewer'])
def update_transaction(current_user, transaction_id):
    data = request.get_json()
    result = TransactionService.update_transaction(transaction_id, current_user.id, current_user.role, data)
    status_code = result.pop('status')
    return jsonify(result), status_code

@transaction_bp.route('/<int:transaction_id>', methods=['GET'])
@token_required()
def get_transaction(current_user, transaction_id):
    result = TransactionService.get_transaction(transaction_id, current_user.id, current_user.role)
    status_code = result.pop('status')
    return jsonify(result), status_code

@transaction_bp.route('/<int:transaction_id>', methods=['DELETE'])
@token_required(roles=['Admin', 'Viewer'])
def delete_transaction(current_user, transaction_id):
    result = TransactionService.delete_transaction(transaction_id, current_user.id, current_user.role)
    status_code = result.pop('status')
    return jsonify(result), status_code

@transaction_bp.route('/', methods=['GET'])
@token_required()
def list_transactions(current_user):
    filters = request.args.to_dict()
    result = TransactionService.list_transactions(current_user.id, current_user.role, filters)
    
    # Check if CSV export was requested
    if 'csv_data' in result:
        output = make_response(result['csv_data'])
        output.headers["Content-Disposition"] = "attachment; filename=transactions_export.csv"
        output.headers["Content-type"] = "text/csv"
        return output
        
    # Not a CSV request, return JSON properly formatted
    status_code = 200 # If it didn't fail earlier, it's ok
    return jsonify(result), status_code
