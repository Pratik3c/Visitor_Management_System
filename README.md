# 🏭 Factory Visitor Management System

A **Flask-based Visitor Management System** designed for factories to securely manage employees, visitors, documents, and entry/exit tracking using **QR codes and email notifications**.

---

## 🚀 Key Highlights

- Secure visitor pre-registration with document upload  
- Admin approval workflow  
- QR-code–based entry/exit system  
- Real-time occupancy tracking  
- Email-based QR code delivery  
- Role-based access control  

---

## ✨ Features

### 🔹 Employee Management
- Register employees
- Generate **static QR codes** for employees with personal vehicles

### 🔹 Visitor Pre-Registration
- Visitors can pre-register
- Upload required documents:
  - POC ID  
  - Vehicle Fitness Certificate  
  - Driving License  
  - Vehicle Insurance  

### 🔹 Admin Approval System
- Review visitor details and uploaded documents
- Approve or reject visitor requests
- Automatic QR generation and email delivery on approval

### 🔹 QR Code System
- **Dynamic QR codes** (valid for 24 hours)
- QR codes sent via email using Flask-Mail
- Guard-side QR scanning for entry & exit logging

### 🔹 Real-Time Dashboard
- Live tracking of factory occupancy
- Categorized view (employees / visitors)

---

## 🛠️ Technologies Used

- Flask  
- Flask-Mail  
- Flask-Login  
- SQLAlchemy  
- python-dotenv  
- QRCode  
- Tailwind CSS  

---

## 📦 Installation

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/your-username/your-repo-name.git
cd your-repo-name
```
### 2️⃣ Install Dependencies
```bash
pip install -r requirements.txt
```
### ▶️ Running the Project
Create and Activate Virtual Environment (Windows)
```bash
python -m venv venv
venv\Scripts\activate
```
Disable .pyc File Generation
``` powershell
$env:PYTHONDONTWRITEBYTECODE=1
```
Run the Flask Application
```bash
flask run
```
📍 Access the application at:
http://localhost:5000

👤 Default Admin Account
Create an admin account by running:

```bash
python scripts/create_admin.py
```

📧 Email Configuration
This project uses Flask-Mail with Gmail SMTP to send QR codes to visitors.

Setup Steps
Enable 2-Factor Authentication on Gmail
https://myaccount.google.com/security

Generate an App Password
https://myaccount.google.com/apppasswords

Select Mail

Copy the 16-character password

Create a .env file

```bash
cp .env.example .env
```
Add your email credentials

env
```
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-16-char-app-password
```
Test Email Configuration

```bash

python scripts/send_test_email.py

```
🔐 Security Best Practices
Email credentials stored in .env (not in code)

.env is excluded via .gitignore

.env.example used as a safe template

App passwords are used instead of Gmail passwords

Secure SMTP connection via TLS

🗂️ Project Structure
```bash
project/
│
├── app.py                 # Main Flask application
├── models.py              # Database models
├── .env                   # Environment variables
├── .env.example           # Environment variable template
│
├── routes/
│   ├── admin.py           # Admin dashboard & approvals
│   ├── visitor.py         # Visitor registration
│   ├── guard.py           # QR scanning & logging
│   ├── employee.py        # Employee management
│   └── auth.py            # Authentication
│
├── templates/             # HTML templates
├── static/                # CSS, JS, assets
├── uploads/               # Uploaded documents
│
├── utils/
│   ├── qr_generator.py    # QR code generation
│   └── email_sender.py    # Email service
│
├── scripts/
│   ├── create_admin.py
│   ├── configure_email.py
│   └── send_test_email.py
│
└── requirements.txt
```
👥 User Roles
- Admin
-- Approve/reject visitors, view & download documents, manage system

- Guard
-- Scan QR codes, log entry and exit

- Employee
-- View personal QR code

- Visitor
-- Pre-register, upload documents, receive QR code via email

🔒 Security Notes
- Documents stored securely in uploads/

- Only admins can access visitor documents

- QR codes expire after 24 hours

- Environment variables are never committed

- TLS-secured email delivery

📌 License
This project is for educational and internal factory use.
