from flask import Blueprint, request, jsonify
from app.services.analytics_service import AnalyticsService
from app.utils.auth_decorator import token_required

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/summary', methods=['GET'])
@token_required()
def get_summary(current_user):
    filters = request.args.to_dict()
    result = AnalyticsService.get_summary(current_user.id, current_user.role, filters)
    status_code = result.pop('status')
    return jsonify(result), status_code

@analytics_bp.route('/category-breakdown/<string:type_filter>', methods=['GET'])
@token_required(roles=['Admin', 'Analyst'])
def get_category_breakdown(current_user, type_filter):
    filters = request.args.to_dict()
    result = AnalyticsService.get_category_breakdown(current_user.id, current_user.role, type_filter, filters)
    status_code = result.pop('status')
    return jsonify(result), status_code

@analytics_bp.route('/monthly-trends', methods=['GET'])
@token_required(roles=['Admin', 'Analyst'])
def get_monthly_trends(current_user):
    filters = request.args.to_dict()
    result = AnalyticsService.get_monthly_summary(current_user.id, current_user.role, filters)
    status_code = result.pop('status')
    return jsonify(result), status_code
