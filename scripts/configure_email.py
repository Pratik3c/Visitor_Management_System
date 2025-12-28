"""
Helper script to configure email settings for the visitor management system.
This script helps you set up Gmail SMTP with Flask-Mail and .env file.
"""

import os
import sys

def print_instructions():
    """Print detailed instructions for email configuration"""
    print("=" * 70)
    print("EMAIL CONFIGURATION GUIDE - Flask-Mail with .env")
    print("=" * 70)
    print()
    print("The visitor management system uses Flask-Mail with Gmail SMTP")
    print("to send QR codes. Email credentials are stored in .env file.")
    print()
    print("STEP 1: Enable 2-Factor Authentication on your Gmail account")
    print("  → Go to: https://myaccount.google.com/security")
    print("  → Enable 2-Step Verification")
    print()
    print("STEP 2: Generate an App Password")
    print("  → Go to: https://myaccount.google.com/apppasswords")
    print("  → Select 'Mail' and your device")
    print("  → Copy the 16-character password")
    print()
    print("STEP 3: Create/Update .env file in project root")
    print("  → The .env file should contain:")
    print()
    print("     MAIL_USERNAME=your-email@gmail.com")
    print("     MAIL_PASSWORD=your-16-char-app-password")
    print()
    print("STEP 4: Test the configuration")
    print("  → Run: python scripts/send_test_email.py")
    print()
    print("=" * 70)
    print()
    print("CURRENT CONFIGURATION:")
    print("-" * 70)
    
    if os.path.exists('.env'):
        print("  ✓ .env file found")
        try:
            from dotenv import load_dotenv
            load_dotenv()
            mail_username = os.getenv('MAIL_USERNAME')
            mail_password = os.getenv('MAIL_PASSWORD')
            
            if mail_username:
                print(f"  MAIL_USERNAME = {mail_username}")
            else:
                print("  MAIL_USERNAME = (not set)")
            
            if mail_password:
                print(f"  MAIL_PASSWORD = {'*' * len(mail_password)} (hidden)")
            else:
                print("  MAIL_PASSWORD = (not set)")
        except Exception as e:
            print(f"  Error reading .env: {e}")
    else:
        print("  ✗ .env file not found")
        print("  Create a .env file using .env.example as template")
    
    print("-" * 70)
    print()
    print("SECURITY NOTES:")
    print("  • Never commit .env file to version control")
    print("  • Add .env to .gitignore")
    print("  • Use .env.example as a template (without real credentials)")
    print("  • App passwords are safer than your main Gmail password")
    print()
    print("=" * 70)

def interactive_setup():
    """Interactive email configuration"""
    print("\nWould you like to create/update the .env file now? (y/n): ", end='')
    choice = input().lower()
    
    if choice != 'y':
        print("Configuration skipped. You can manually create .env file later.")
        return
    
    print("\nEnter your Gmail address: ", end='')
    email = input()
    
    print("Enter your Gmail app password (16 characters): ", end='')
    password = input()
    
    try:
        env_content = f"""# Email Configuration
# For Gmail, use your Gmail address and an App Password (not your regular password)
# Generate App Password: https://myaccount.google.com/apppasswords
MAIL_USERNAME={email}
MAIL_PASSWORD={password}
"""
        
        with open('.env', 'w') as f:
            f.write(env_content)
        
        print("\n✓ .env file created/updated successfully!")
        print("✓ Run 'python scripts/send_test_email.py' to test")
        print("\n⚠ IMPORTANT: Add .env to .gitignore to keep credentials secure")
        
    except Exception as e:
        print(f"\n✗ Error creating .env file: {e}")
        print("Please manually create .env file with your credentials")

if __name__ == '__main__':
    print_instructions()
    interactive_setup()
