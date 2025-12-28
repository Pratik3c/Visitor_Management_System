"""
Test script to verify email system is working with .env configuration
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from utils.email_sender import send_qr_code_email
from utils.qr_generator import generate_qr_code
import io

def test_email_system():
    """Test the complete email system with QR code"""
    app = create_app()
    
    with app.app_context():
        print("=" * 60)
        print("Testing Email System with .env Configuration")
        print("=" * 60)
        
        # Check if email is configured
        if not app.config.get('MAIL_USERNAME') or not app.config.get('MAIL_PASSWORD'):
            print("\n❌ ERROR: Email credentials not found in .env file")
            print("\nPlease ensure your .env file contains:")
            print("MAIL_USERNAME=your-email@gmail.com")
            print("MAIL_PASSWORD=your-app-password")
            return False
        
        print(f"\n✓ Email configured: {app.config['MAIL_USERNAME']}")
        print(f"✓ SMTP Server: {app.config['MAIL_SERVER']}:{app.config['MAIL_PORT']}")
        
        # Get test email address
        test_email = input("\nEnter email address to send test QR code to: ").strip()
        
        if not test_email:
            print("❌ No email address provided")
            return False
        
        print(f"\n📧 Preparing to send test email to: {test_email}")
        
        # Generate test QR code
        print("🔄 Generating test QR code...")
        qr_data = "TEST-VISITOR-12345"
        qr_image = generate_qr_code(qr_data)
        
        # Convert PIL Image to bytes
        img_byte_arr = io.BytesIO()
        qr_image.save(img_byte_arr, format='PNG')
        img_byte_arr.seek(0)
        
        # Send email
        print("📤 Sending email with QR code...")
        success = send_qr_code_email(
            recipient_email=test_email,
            visitor_name="Test Visitor",
            visit_date="2025-02-15",
            qr_image_bytes=img_byte_arr.getvalue()
        )
        
        if success:
            print("\n✅ SUCCESS! Test email sent successfully!")
            print(f"📬 Check inbox at: {test_email}")
            print("\nIf you don't see the email:")
            print("1. Check your spam/junk folder")
            print("2. Verify the email address is correct")
            print("3. Check your Gmail app password is valid")
            return True
        else:
            print("\n❌ FAILED to send email")
            print("\nTroubleshooting:")
            print("1. Verify your .env file has correct credentials")
            print("2. Ensure you're using a Gmail App Password (not regular password)")
            print("3. Check your internet connection")
            return False

if __name__ == '__main__':
    test_email_system()
