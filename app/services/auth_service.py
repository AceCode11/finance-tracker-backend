import jwt
import datetime
from flask import current_app
from app.models.user import User
from app import db

class AuthService:
    
    @staticmethod
    def login(data):
        if not data or not data.get('username') or not data.get('password'):
            return {'message': 'Missing username or password', 'status': 400}
            
        user = User.query.filter_by(username=data['username']).first()
        
        if not user or not user.check_password(data['password']):
            return {'message': 'Invalid credentials', 'status': 401}
            
        if not user.is_approved:
            return {'message': 'Account pending admin approval', 'status': 403}
            
        # Generate Token
        token = jwt.encode({
            'user_id': user.id,
            'role': user.role,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(seconds=current_app.config['JWT_ACCESS_TOKEN_EXPIRES'])
        }, current_app.config['SECRET_KEY'], algorithm="HS256")
        
        return {
            'message': 'Login successful',
            'token': token,
            'user': user.to_dict(),
            'status': 200
        }

    @staticmethod
    def signup(data):
        if not data or not data.get('username') or not data.get('password') or not data.get('email'):
            return {'message': 'Missing required fields (username, email, password)', 'status': 400}
            
        if User.query.filter_by(username=data['username']).first():
            return {'message': 'Username already exists', 'status': 400}
            
        if User.query.filter_by(email=data['email']).first():
            return {'message': 'Email already exists', 'status': 400}
            
        # Optional role assignment (defaults to Viewer)
        role = data.get('role', 'Viewer')
        if role not in ['Admin', 'Analyst', 'Viewer']:
             return {'message': 'Invalid role specified', 'status': 400}
             
        # Security: Analyst requires approval
        is_approved = True if role == 'Viewer' else False
            
        new_user = User(username=data['username'], email=data['email'], role=role, is_approved=is_approved)
        new_user.set_password(data['password'])
        
        db.session.add(new_user)
        db.session.commit()
        
        return {
            'message': 'User registered successfully. Analysts require admin approval.',
            'user': new_user.to_dict(),
            'status': 201
        }
        
    @staticmethod
    def change_password(user_id, data):
        if not data or not data.get('current_password') or not data.get('new_password'):
            return {'message': 'Missing password fields', 'status': 400}
            
        user = User.query.get(user_id)
        if not user or not user.check_password(data['current_password']):
            return {'message': 'Invalid current password', 'status': 401}
            
        user.set_password(data['new_password'])
        db.session.commit()
        
        return {'message': 'Password changed successfully', 'status': 200}
