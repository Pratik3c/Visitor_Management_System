# Factory Visitor Management System

A comprehensive Flask-based visitor management system for factories with QR code generation, document management, and real-time tracking.

## Features

- **Employee Management**: Register employees with static QR codes for those with own cars
- **Visitor Pre-registration**: Visitors can pre-register with document uploads
- **Admin Approval System**: Admins review and approve/reject visitor requests
- **Document Viewing**: Admins can view and download visitor documents (POC ID, vehicle fitness, license, insurance)
- **Dynamic QR Codes**: Time-limited QR codes sent via email to approved visitors
- **Email Notifications**: Automatic QR code delivery to visitor email upon approval using Flask-Mail
- **Guard Scanner**: QR scanning interface for entry/exit logging
- **Real-time Dashboard**: Track current occupancy by category

## Installation

1. Install dependencies:
\`\`\`bash
pip install -r requirements.txt
\`\`\`

2. Configure email settings:

   **Create a `.env` file in the project root:**
   \`\`\`bash
   cp .env.example .env
   \`\`\`

   **Edit `.env` with your Gmail credentials:**
   \`\`\`
   MAIL_USERNAME=your-email@gmail.com
   MAIL_PASSWORD=your-16-char-app-password
   \`\`\`

   For detailed email setup instructions, run:
   \`\`\`bash
   python scripts/configure_email.py
   \`\`\`

3. Run the application:
\`\`\`bash
python app.py
\`\`\`

4. Access the application at `http://localhost:5000`

## Default Admin Account

Create an admin account by running:
\`\`\`bash
python scripts/create_admin.py
\`\`\`

## Email Configuration

The system uses **Flask-Mail** with Gmail SMTP to send QR codes to visitors. Email credentials are stored securely in a `.env` file.

### Setup Steps:

1. **Enable 2-Factor Authentication** on your Gmail account
   - Go to: https://myaccount.google.com/security
   - Enable 2-Step Verification

2. **Generate an App Password**
   - Go to: https://myaccount.google.com/apppasswords
   - Select 'Mail' and your device
   - Copy the 16-character password

3. **Create `.env` file** with your credentials:
   \`\`\`
   MAIL_USERNAME=your-email@gmail.com
   MAIL_PASSWORD=your-16-char-app-password
   \`\`\`

4. **Test the configuration:**
   \`\`\`bash
   python scripts/send_test_email.py
   \`\`\`

### Security Best Practices:
- ✓ Email credentials are stored in `.env` file (not in code)
- ✓ `.env` file should be added to `.gitignore`
- ✓ Use `.env.example` as a template (without real credentials)
- ✓ App passwords are safer than your main Gmail password

## Admin Features

### Document Management
- View uploaded documents directly in browser (PDF, images)
- Download documents for offline review
- Secure access - only admins can view visitor documents
- Document types: POC ID, Vehicle Fitness Certificate, Driving License, Vehicle Insurance

### Visitor Request Review
- Review all visitor details before approval
- View all uploaded documents
- Approve requests to generate and email QR codes
- Reject requests with reason

## Project Structure

- `app.py` - Main Flask application with Flask-Mail configuration
- `models.py` - Database models
- `.env` - Email credentials (create from .env.example)
- `.env.example` - Template for environment variables
- `routes/` - Route handlers for different modules
  - `admin.py` - Admin dashboard and document viewing
  - `visitor.py` - Visitor registration and requests
  - `guard.py` - QR scanning and logging
  - `employee.py` - Employee management
  - `auth.py` - Authentication
- `templates/` - HTML templates
- `static/` - CSS, JS, and static assets
- `utils/` - Utility functions
  - `qr_generator.py` - Static and dynamic QR code generation
  - `email_sender.py` - Flask-Mail email delivery with QR codes
- `uploads/` - Document storage
- `scripts/` - Helper scripts
  - `create_admin.py` - Create admin user
  - `configure_email.py` - Interactive email setup with .env
  - `send_test_email.py` - Test Flask-Mail functionality

## User Roles

- **Admin**: Approve/reject visitor requests, view/download documents, manage system
- **Guard**: Scan QR codes, log entry/exit
- **Employee**: View own QR code
- **Visitor**: Pre-register, upload documents, receive QR codes via email

## Technologies

- Flask (Python web framework)
- Flask-Mail (Email sending)
- Flask-Login (Authentication)
- SQLAlchemy (ORM)
- python-dotenv (Environment variable management)
- QRCode (QR generation)
- Tailwind CSS (UI styling)

## Security Notes

- All documents are stored securely in the `uploads/` directory
- Only admins can access visitor documents
- QR codes are time-limited (24 hours validity)
- Email credentials stored in `.env` file (never committed to git)
- Flask-Mail handles secure SMTP connections with TLS
- App passwords are more secure than regular passwords
