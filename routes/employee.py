from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import Employee, User
from app import db
from utils.qr_generator import generate_static_qr
from werkzeug.security import generate_password_hash

bp = Blueprint('employee', __name__, url_prefix='/employee')

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # Create user account
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'error')
            return redirect(url_for('employee.register'))
        
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            role='employee'
        )
        db.session.add(user)
        db.session.flush()
        
        # Create employee profile
        employee_id = request.form.get('employee_id')
        full_name = request.form.get('full_name')
        department = request.form.get('department')
        phone = request.form.get('phone')
        transport_mode = request.form.get('transport_mode')
        vehicle_number = request.form.get('vehicle_number')
        
        employee = Employee(
            user_id=user.id,
            employee_id=employee_id,
            full_name=full_name,
            department=department,
            phone=phone,
            transport_mode=transport_mode,
            vehicle_number=vehicle_number if transport_mode == 'own_car' else None
        )
        
        # Generate static QR for employees with own car
        if transport_mode == 'own_car':
            qr_code = generate_static_qr(employee_id, full_name)
            employee.static_qr_code = qr_code
        
        db.session.add(employee)
        db.session.commit()
        
        flash('Employee registered successfully!', 'success')
        return redirect(url_for('employee.view_qr', employee_id=employee.id))
    
    return render_template('employee/register.html')

@bp.route('/qr/<int:employee_id>')
@login_required
def view_qr(employee_id):
    employee = Employee.query.get_or_404(employee_id)
    
    if current_user.role == 'employee' and current_user.id != employee.user_id:
        flash('Unauthorized access', 'error')
        return redirect(url_for('dashboard.dashboard'))
    
    # Check if current user is the employee or an admin/guard
    if current_user.role not in ['admin', 'guard'] and current_user.id != employee.user_id:
        flash('Unauthorized access', 'error')
        return redirect(url_for('dashboard.dashboard'))
    
    return render_template('employee/qr_code.html', employee=employee)

@bp.route('/list')
@login_required
def list_employees():
    if current_user.role not in ['admin', 'guard']:
        flash('Unauthorized access', 'error')
        return redirect(url_for('dashboard.dashboard'))
    
    q = request.args.get('q', '', type=str).strip()
    if q:
        # Using ilike for case-insensitive search; matching anywhere in the string
        search = f"%{q}%"
        employees = (
            Employee.query.filter(
                (Employee.employee_id.ilike(search)) |
                (Employee.full_name.ilike(search))
            )
            .order_by(Employee.full_name.asc())
            .all()
        )
    else:
        employees = Employee.query.order_by(Employee.full_name.asc()).all()
    
    return render_template('employee/list.html', employees=employees, q=q)
