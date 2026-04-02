from app import create_app, db
from app.models.user import User
from app.models.transaction import Transaction

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'Transaction': Transaction}

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Optionally create an initial admin and analyst user here if none exists
        if not User.query.filter_by(role='Admin').first():
            admin = User(username='admin', email='admin@finance.local', role='Admin')
            admin.set_password('admin123')
            db.session.add(admin)
            print("Default admin created: admin@finance.local / admin123")
            
        if not User.query.filter_by(role='Analyst').first():
            analyst = User(username='analyst', email='analyst@finance.local', role='Analyst')
            analyst.set_password('analyst123')
            db.session.add(analyst)
            print("Default analyst created: analyst@finance.local / analyst123")

        # Commit seeder additions
        db.session.commit()
    
    app.run(debug=True)
