import datetime
from app.models.transaction import Transaction
from app.utils.helpers import paginate
from app import db

class TransactionService:

    @staticmethod
    def create_transaction(user_id, data):
        required_fields = ['amount', 'type', 'category', 'date']
        for field in required_fields:
            if field not in data:
                return {'message': f'Missing highly required field: {field}', 'status': 400}
                
        if data['type'] not in ['income', 'expense']:
            return {'message': 'Type must be either "income" or "expense"', 'status': 400}
            
        try:
            amount = float(data['amount'])
            date_obj = datetime.datetime.strptime(data['date'], '%Y-%m-%d').date()
        except ValueError:
            return {'message': 'Invalid amount or date format (use YYYY-MM-DD)', 'status': 400}

        transaction = Transaction(
            user_id=user_id,
            amount=amount,
            type=data['type'],
            category=data['category'],
            date=date_obj,
            note=data.get('note', '')
        )
        
        db.session.add(transaction)
        db.session.commit()
        return {'message': 'Transaction created successfully', 'transaction': transaction.to_dict(), 'status': 201}

    @staticmethod
    def update_transaction(transaction_id, user_id, user_role, data):
        transaction = Transaction.query.get(transaction_id)
        if not transaction:
             return {'message': 'Transaction not found', 'status': 404}
             
        # Only Admins and Analysts can update ANY transaction. Viewers only their own.
        if user_role == 'Viewer' and transaction.user_id != user_id:
             return {'message': 'Unauthorized to update this transaction', 'status': 403}

        if 'amount' in data:
            try:
                transaction.amount = float(data['amount'])
            except ValueError:
                return {'message': 'Invalid amount', 'status': 400}
                
        if 'type' in data:
            if data['type'] not in ['income', 'expense']:
                 return {'message': 'Type must be either "income" or "expense"', 'status': 400}
            transaction.type = data['type']
            
        if 'category' in data:
            transaction.category = data['category']
            
        if 'date' in data:
             try:
                 transaction.date = datetime.datetime.strptime(data['date'], '%Y-%m-%d').date()
             except ValueError:
                 return {'message': 'Invalid date format', 'status': 400}
                 
        if 'note' in data:
            transaction.note = data['note']
            
        db.session.commit()
        return {'message': 'Transaction updated successfully', 'transaction': transaction.to_dict(), 'status': 200}

    @staticmethod
    def get_transaction(transaction_id, user_id, user_role):
        transaction = Transaction.query.get(transaction_id)
        if not transaction:
            return {'message': 'Transaction not found', 'status': 404}
            
        # Admins and Analysts can see all. Viewers only see their own.
        if user_role == 'Viewer' and transaction.user_id != user_id:
             return {'message': 'Unauthorized to view this transaction', 'status': 403}

        return {'transaction': transaction.to_dict(), 'status': 200}
        
    @staticmethod
    def delete_transaction(transaction_id, user_id, user_role):
        transaction = Transaction.query.get(transaction_id)
        if not transaction:
             return {'message': 'Transaction not found', 'status': 404}
        
        # Only Admins can delete ANY transaction. Analysts cannot delete. Viewers can delete their own.
        if user_role == 'Analyst':
             return {'message': 'Analysts are not authorized to delete transactions', 'status': 403}
             
        if user_role == 'Viewer' and transaction.user_id != user_id:
             return {'message': 'Unauthorized to delete this transaction', 'status': 403}
             
        db.session.delete(transaction)
        db.session.commit()
        return {'message': 'Transaction deleted successfully', 'status': 200}

    @staticmethod
    def list_transactions(user_id, user_role, filters):
        query = Transaction.query
        
        # Access control
        if user_role == 'Viewer':
            query = query.filter_by(user_id=user_id)
            
        # Apply filters
        if filters.get('type'):
            query = query.filter(Transaction.type == filters['type'])
        if filters.get('category'):
            query = query.filter(Transaction.category == filters['category'])
        if filters.get('start_date'):
            try:
                start_date = datetime.datetime.strptime(filters['start_date'], '%Y-%m-%d').date()
                query = query.filter(Transaction.date >= start_date)
            except ValueError:
                pass
        if filters.get('end_date'):
            try:
                end_date = datetime.datetime.strptime(filters['end_date'], '%Y-%m-%d').date()
                query = query.filter(Transaction.date <= end_date)
            except ValueError:
                pass
                
        # Order by date descending by default
        query = query.order_by(Transaction.date.desc())
        
        # Check if CSV export is requested, if not paginate
        if filters.get('export_csv') == 'true':
            from app.utils.helpers import generate_csv
            transactions = query.all()
            return {'csv_data': generate_csv(transactions), 'status': 200}
            
        # Return paginated response
        return paginate(query)
