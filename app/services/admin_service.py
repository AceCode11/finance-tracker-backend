from app.models.user import User
from app import db

class AdminService:
    
    @staticmethod
    def get_pending_users():
        # Get users where is_approved is False (usually pending Analysts)
        pending = User.query.filter_by(is_approved=False).all()
        return {
            'pending_users': [u.to_dict() for u in pending],
            'status': 200
        }

    @staticmethod
    def approve_user(user_id):
        user = User.query.get(user_id)
        if not user:
            return {'message': 'User not found', 'status': 404}
            
        if user.is_approved:
            return {'message': 'User is already approved', 'status': 400}
            
        user.is_approved = True
        db.session.commit()
        return {'message': f'User {user.username} approved successfully', 'status': 200}
