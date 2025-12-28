import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app, db
from models import User, Employee, Visitor

def test_database():
    with app.app_context():
        try:
            # Test database connection
            user_count = User.query.count()
            employee_count = Employee.query.count()
            visitor_count = Visitor.query.count()
            
            print("Database connection successful!")
            print(f"Total users: {user_count}")
            print(f"Total employees: {employee_count}")
            print(f"Total visitors: {visitor_count}")
            
            # List all users
            if user_count > 0:
                print("\nRegistered users:")
                users = User.query.all()
                for user in users:
                    print(f"  - {user.username} ({user.role})")
            else:
                print("\nNo users found. Run 'python scripts/init_db.py' to create default users.")
                
        except Exception as e:
            print(f"Database error: {e}")
            print("\nPlease run: python scripts/init_db.py")

if __name__ == '__main__':
    test_database()
