from functools import wraps
from flask import request, jsonify, current_app
import jwt
from app.models.user import User

def token_required(roles=None):
    """
    Decorator to check for a valid JWT token.
    Optionally enforces role-based access control.
    """
    if roles is None:
        roles = []

    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            token = None
            if 'Authorization' in request.headers:
                auth_header = request.headers['Authorization']
                if auth_header.startswith('Bearer '):
                    token = auth_header.split(" ")[1]

            if not token:
                return jsonify({'message': 'Token is missing!'}), 401

            try:
                data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=["HS256"])
                current_user = User.query.filter_by(id=data['user_id']).first()
                if not current_user:
                    return jsonify({'message': 'User not found!'}), 401

                # Role check
                if roles and current_user.role not in roles:
                    return jsonify({'message': 'Access denied: insufficient privileges!'}), 403

            except jwt.ExpiredSignatureError:
                return jsonify({'message': 'Token has expired!'}), 401
            except jwt.InvalidTokenError:
                return jsonify({'message': 'Token is invalid!'}), 401

            return f(current_user, *args, **kwargs)

        return decorated
    return decorator
