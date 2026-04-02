import csv
import io
from flask import request

def paginate(query):
    """
    Apply pagination to a SQLAlchemy query based on request arguments.
    """
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return {
        'items': [item.to_dict() for item in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': pagination.page,
        'per_page': pagination.per_page,
        'has_next': pagination.has_next,
        'has_prev': pagination.has_prev
    }

def generate_csv(transactions):
    """
    Generate a CSV response given a list of Transaction models.
    """
    si = io.StringIO()
    writer = csv.writer(si)
    writer.writerow(['ID', 'Amount', 'Type', 'Category', 'Date', 'Note'])
    
    for t in transactions:
        writer.writerow([t.id, t.amount, t.type, t.category, t.date.isoformat(), t.note or ''])
        
    return si.getvalue()
