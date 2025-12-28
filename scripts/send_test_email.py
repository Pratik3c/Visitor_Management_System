"""
Test script to verify email configuration and QR code sending functionality.
This script demonstrates how the email system works with Flask-Mail.
"""

import sys
import os

# Add parent directory to path to import app modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from dotenv import load_dotenv

load_dotenv()

def test_email_sending():
    """Test the email sending functionality"""
    print("=" * 60)
    print("Testing Email QR Code Sending System (Flask-Mail)")
    print("=" * 60)
    
    mail_username = os.getenv('MAIL_USERNAME')
    mail_password = os.getenv('MAIL_PASSWORD')
    
    if not mail_username or not mail_password:
        print("\n✗ ERROR: Email credentials not found in .env file")
        print("\nPlease create a .env file with:")
        print("  MAIL_USERNAME=your-email@gmail.com")
        print("  MAIL_PASSWORD=your-app-password")
        print("\nGenerate Gmail App Password at:")
        print("  https://myaccount.google.com/apppasswords")
        return
    
    print(f"\n✓ Email configured: {mail_username}")
    
    from app import app
    from utils.email_sender import send_qr_email
    from utils.qr_generator import generate_dynamic_qr
    from datetime import datetime, timedelta
    
    with app.app_context():
        # Generate a test QR code
        print("\n1. Generating test QR code...")
        visit_date = datetime.now() + timedelta(days=1)
        qr_code, token, expires_at = generate_dynamic_qr(
            visit_request_id=999,
            visitor_name="Test Visitor",
            visit_date=visit_date
        )
        print(f"   ✓ QR code generated successfully")
        print(f"   Token: {token[:20]}...")
        print(f"   Expires: {expires_at}")
        
        # Test email sending
        print("\n2. Sending test email...")
        recipient_email = input("   Enter recipient email address: ")
        
        success = send_qr_email(
            recipient_email=recipient_email,
            recipient_name="Test Visitor",
            qr_code_base64=qr_code,
            visit_date=visit_date.strftime('%B %d, %Y'),
            purpose="Testing email functionality"
        )
        
        if success:
            print(f"   ✓ Email sent successfully to {recipient_email}")
            print("\n" + "=" * 60)
            print("SUCCESS! Check your inbox for the QR code email.")
            print("=" * 60)
            print("\nIf you don't see the email:")
            print("  1. Check your spam/junk folder")
            print("  2. Wait a few minutes for delivery")
            print("  3. Verify the recipient email is correct")
        else:
            print(f"   ✗ Email sending failed")
            print("\n" + "=" * 60)
            print("FAILED! Check your .env file configuration:")
            print("  - MAIL_USERNAME: Your Gmail address")
            print("  - MAIL_PASSWORD: Your Gmail app password")
            print("  - Enable 2FA and generate app password at:")
            print("    https://myaccount.google.com/apppasswords")
            print("=" * 60)

if __name__ == '__main__':
    test_email_sending()
