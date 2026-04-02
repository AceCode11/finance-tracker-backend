from app.models.transaction import Transaction
from sqlalchemy import func
from app import db
import datetime

class AnalyticsService:

    @staticmethod
    def get_summary(user_id, user_role, filters):
        # Base query
        query = db.session.query(
            Transaction.type,
            func.sum(Transaction.amount).label('total_amount')
        )
        
        # Access control
        if user_role == 'Viewer':
            query = query.filter(Transaction.user_id == user_id)
            
        # Apply filters (e.g., specific month/year)
        if filters.get('year'):
            query = query.filter(func.extract('year', Transaction.date) == int(filters['year']))
        if filters.get('month'):
             query = query.filter(func.extract('month', Transaction.date) == int(filters['month']))
             
        # Group by type to get totals
        results = query.group_by(Transaction.type).all()
        
        total_income = 0
        total_expense = 0
        
        for r in results:
            if r.type == 'income':
                total_income = r.total_amount
            elif r.type == 'expense':
                total_expense = r.total_amount
                
        current_balance = total_income - total_expense
        
        return {
            'total_income': total_income,
            'total_expense': total_expense,
            'current_balance': current_balance,
            'status': 200
        }

    @staticmethod
    def get_category_breakdown(user_id, user_role, type_filter, filters):
        if type_filter not in ['income', 'expense']:
             return {'message': 'Invalid type for category breakdown. Must be income or expense', 'status': 400}
             
        query = db.session.query(
            Transaction.category,
            func.sum(Transaction.amount).label('total_amount'),
            func.count(Transaction.id).label('transaction_count')
        ).filter(Transaction.type == type_filter)
        
        if user_role == 'Viewer':
            query = query.filter(Transaction.user_id == user_id)
            
        # Apply date filters
        if filters.get('start_date'):
            query = query.filter(Transaction.date >= filters['start_date'])
        if filters.get('end_date'):
            query = query.filter(Transaction.date <= filters['end_date'])
            
        results = query.group_by(Transaction.category).all()
        
        breakdown = [
            {'category': row.category, 'total': row.total_amount, 'count': row.transaction_count}
            for row in results
        ]
        
        return {'breakdown': breakdown, 'type': type_filter, 'status': 200}

    @staticmethod
    def get_monthly_summary(user_id, user_role, filters):
        """Returns monthly income/expense totals for charting."""
        query = db.session.query(
            func.strftime('%Y-%m', Transaction.date).label('month'),
            Transaction.type,
            func.sum(Transaction.amount).label('total')
        )

        if user_role == 'Viewer':
            query = query.filter(Transaction.user_id == user_id)

        if filters.get('year'):
            query = query.filter(func.strftime('%Y', Transaction.date) == str(filters['year']))

        results = query.group_by('month', Transaction.type).order_by('month').all()

        months = {}
        for row in results:
            if row.month not in months:
                months[row.month] = {'month': row.month, 'income': 0, 'expense': 0}
            months[row.month][row.type] = row.total

        return {
            'monthly_data': list(months.values()),
            'status': 200
        }
