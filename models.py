from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # admin, guard, employee, visitor
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    employee = db.relationship('Employee', backref='user', uselist=False, cascade='all, delete-orphan')
    visitor = db.relationship('Visitor', backref='user', uselist=False, cascade='all, delete-orphan')

class Employee(db.Model):
    __tablename__ = 'employees'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    employee_id = db.Column(db.String(50), unique=True, nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    transport_mode = db.Column(db.String(20), nullable=False)  # own_car, company_bus
    vehicle_number = db.Column(db.String(20))
    static_qr_code = db.Column(db.Text)  # Base64 encoded QR code
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    visit_logs = db.relationship('VisitLog', backref='employee', lazy=True)

class Visitor(db.Model):
    __tablename__ = 'visitors'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    company = db.Column(db.String(100))
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    visitor_type = db.Column(db.String(50), nullable=False)  # supplier, pickup, contractor, etc.
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    visit_requests = db.relationship('VisitRequest', backref='visitor', lazy=True, cascade='all, delete-orphan')
    documents = db.relationship('Document', backref='visitor', lazy=True, cascade='all, delete-orphan')

class VisitRequest(db.Model):
    __tablename__ = 'visit_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    visitor_id = db.Column(db.Integer, db.ForeignKey('visitors.id'), nullable=False)
    purpose = db.Column(db.Text, nullable=False)
    visit_date = db.Column(db.Date, nullable=False)
    visit_time = db.Column(db.Time, nullable=False)
    poc_name = db.Column(db.String(100), nullable=False)  # Point of Contact
    poc_department = db.Column(db.String(100))
    poc_phone = db.Column(db.String(20))
    vehicle_number = db.Column(db.String(20))
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    dynamic_qr_code = db.Column(db.Text)  # Base64 encoded QR code
    qr_token = db.Column(db.String(100), unique=True)  # Unique token for QR
    qr_expires_at = db.Column(db.DateTime)
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    approved_at = db.Column(db.DateTime)
    rejection_reason = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    visit_logs = db.relationship('VisitLog', backref='visit_request', lazy=True)
    approver = db.relationship('User', foreign_keys=[approved_by])

class VisitLog(db.Model):
    __tablename__ = 'visit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    visit_request_id = db.Column(db.Integer, db.ForeignKey('visit_requests.id'), nullable=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=True)
    entry_time = db.Column(db.DateTime, default=datetime.utcnow)
    exit_time = db.Column(db.DateTime)
    guard_entry = db.Column(db.Integer, db.ForeignKey('users.id'))
    guard_exit = db.Column(db.Integer, db.ForeignKey('users.id'))
    notes = db.Column(db.Text)
    
    # Relationships
    entry_guard = db.relationship('User', foreign_keys=[guard_entry])
    exit_guard = db.relationship('User', foreign_keys=[guard_exit])

class Document(db.Model):
    __tablename__ = 'documents'
    
    id = db.Column(db.Integer, primary_key=True)
    visitor_id = db.Column(db.Integer, db.ForeignKey('visitors.id'), nullable=False)
    document_type = db.Column(db.String(50), nullable=False)  # poc_id, vehicle_fitness, license, insurance
    file_path = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255))
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
