import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app, db
from models import User
from werkzeug.security import generate_password_hash

def create_guard():
    with app.app_context():
        # Create tables if they don't exist
        db.create_all()
        
        # Check if guard exists
        guard = User.query.filter_by(username='guard').first()
        
        if guard:
            print("Guard user already exists!")
            return
        
        # Create guard user
        guard = User(
            username='guard',
            email='guard@factory.com',
            password_hash=generate_password_hash('guard123'),
            role='guard'
        )
        
        db.session.add(guard)
        db.session.commit()
        
        print("Guard user created successfully!")
        print("Username: guard")
        print("Password: guard123")
        print("Please change the password after first login!")

if __name__ == '__main__':
    create_guard()
