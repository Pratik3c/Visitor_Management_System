import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app, db
from models import User
from werkzeug.security import generate_password_hash

def init_database():
    with app.app_context():
        # Create all tables
        db.create_all()
        print("Database tables created successfully!")
        
        # Create admin user if not exists
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@factory.com',
                password_hash=generate_password_hash('admin123'),
                role='admin'
            )
            db.session.add(admin)
            print("Admin user created!")
            print("  Username: admin")
            print("  Password: admin123")
        else:
            print("Admin user already exists!")
        
        # Create guard user if not exists
        guard = User.query.filter_by(username='guard').first()
        if not guard:
            guard = User(
                username='guard',
                email='guard@factory.com',
                password_hash=generate_password_hash('guard123'),
                role='guard'
            )
            db.session.add(guard)
            print("Guard user created!")
            print("  Username: guard")
            print("  Password: guard123")
        else:
            print("Guard user already exists!")
        
        db.session.commit()
        print("\nDatabase initialization complete!")
        print("You can now run the application with: flask run")

if __name__ == '__main__':
    init_database()
