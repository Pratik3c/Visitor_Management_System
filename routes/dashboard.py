from flask import Blueprint, render_template, jsonify, redirect, url_for
from flask_login import login_required, current_user
from models import VisitLog, VisitRequest, Employee, Visitor
from app import db
from datetime import datetime, timedelta
from sqlalchemy import func
from utils.time_utils import ist_today

bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')

@bp.route('/')
@login_required
def dashboard():
    if current_user.role == 'employee':
        employee = Employee.query.filter_by(user_id=current_user.id).first()
        if employee:
            return redirect(url_for('employee.view_qr', employee_id=employee.id))
        return redirect(url_for('employee.register'))
    
    elif current_user.role == 'visitor':
        return redirect(url_for('visitor.my_requests'))
    
    # Get current people inside
    active_logs = VisitLog.query.filter_by(exit_time=None).all()
    
    # Count by category
    employees_inside = sum(1 for log in active_logs if log.employee_id is not None)
    visitors_inside = sum(1 for log in active_logs if log.visit_request_id is not None)
    
    # Get today's statistics
    today = ist_today()
    today_entries = VisitLog.query.filter(
        func.date(VisitLog.entry_time) == today
    ).count()
    
    today_exits = VisitLog.query.filter(
        func.date(VisitLog.exit_time) == today
    ).count()
    
    # Pending approvals (for admin)
    pending_requests = 0
    if current_user.role == 'admin':
        pending_requests = VisitRequest.query.filter_by(status='pending').count()
    
    # Recent activity
    recent_logs = VisitLog.query.order_by(VisitLog.entry_time.desc()).limit(10).all()
    
    return render_template('dashboard/index.html',
                         employees_inside=employees_inside,
                         visitors_inside=visitors_inside,
                         total_inside=len(active_logs),
                         today_entries=today_entries,
                         today_exits=today_exits,
                         pending_requests=pending_requests,
                         recent_logs=recent_logs,
                         active_logs=active_logs)

@bp.route('/api/stats')
@login_required
def api_stats():
    """API endpoint for real-time statistics"""
    active_logs = VisitLog.query.filter_by(exit_time=None).all()
    
    employees_inside = sum(1 for log in active_logs if log.employee_id is not None)
    visitors_inside = sum(1 for log in active_logs if log.visit_request_id is not None)
    
    today = ist_today()
    today_entries = VisitLog.query.filter(
        func.date(VisitLog.entry_time) == today
    ).count()
    
    return jsonify({
        'employees_inside': employees_inside,
        'visitors_inside': visitors_inside,
        'total_inside': len(active_logs),
        'today_entries': today_entries
    })
