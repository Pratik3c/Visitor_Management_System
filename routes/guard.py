from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import VisitLog, VisitRequest, Employee, Visitor
from app import db
from utils.qr_generator import verify_qr_code
from datetime import datetime
import json
from utils.time_utils import ist_now, ist_today

bp = Blueprint('guard', __name__, url_prefix='/guard')

def guard_required(f):
    """Decorator to require guard or admin role"""
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role not in ['guard', 'admin']:
            flash('Guard access required', 'error')
            return redirect(url_for('dashboard.dashboard'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@bp.route('/scanner')
@login_required
@guard_required
def scanner():
    # Get current people inside
    active_logs = VisitLog.query.filter_by(exit_time=None).all()
    
    return render_template('guard/scanner.html', active_logs=active_logs)

@bp.route('/scan', methods=['POST'])
@login_required
@guard_required
def scan_qr():
    try:
        data = request.get_json()
        qr_data = data.get('qr_data')
        
        if not qr_data:
            return jsonify({'success': False, 'error': 'No QR data provided'}), 400
        
        # Verify QR code
        verification = verify_qr_code(qr_data)
        
        if not verification['valid']:
            return jsonify({'success': False, 'error': verification['error']}), 400
        
        # Handle employee QR code
        if verification['type'] == 'employee':
            employee = Employee.query.filter_by(employee_id=verification['employee_id']).first()
            
            if not employee:
                return jsonify({'success': False, 'error': 'Employee not found'}), 404
            
            # Check if employee has an active entry
            active_log = VisitLog.query.filter_by(
                employee_id=employee.id,
                exit_time=None
            ).first()
            
            if active_log:
                # Log exit
                active_log.exit_time = ist_now()
                active_log.guard_exit = current_user.id
                db.session.commit()
                
                return jsonify({
                    'success': True,
                    'action': 'exit',
                    'person_type': 'employee',
                    'name': employee.full_name,
                    'employee_id': employee.employee_id,
                    'entry_time': active_log.entry_time.strftime('%I:%M %p'),
                    'exit_time': active_log.exit_time.strftime('%I:%M %p')
                })
            else:
                # Log entry
                visit_log = VisitLog(
                    employee_id=employee.id,
                    entry_time=ist_now(),
                    guard_entry=current_user.id
                )
                db.session.add(visit_log)
                db.session.commit()
                
                return jsonify({
                    'success': True,
                    'action': 'entry',
                    'person_type': 'employee',
                    'name': employee.full_name,
                    'employee_id': employee.employee_id,
                    'department': employee.department,
                    'entry_time': visit_log.entry_time.strftime('%I:%M %p')
                })
        
        # Handle visitor QR code
        elif verification['type'] == 'visitor':
            visit_request = VisitRequest.query.get(verification['visit_request_id'])
            
            if not visit_request:
                return jsonify({'success': False, 'error': 'Visit request not found'}), 404
            
            if visit_request.status != 'approved':
                return jsonify({'success': False, 'error': 'Visit request not approved'}), 400
            
            if visit_request.qr_token != verification['token']:
                return jsonify({'success': False, 'error': 'Invalid QR token'}), 400
            
            # Check if visitor has an active entry
            active_log = VisitLog.query.filter_by(
                visit_request_id=visit_request.id,
                exit_time=None
            ).first()
            
            if active_log:
                # Log exit
                active_log.exit_time = ist_now()
                active_log.guard_exit = current_user.id
                db.session.commit()
                
                return jsonify({
                    'success': True,
                    'action': 'exit',
                    'person_type': 'visitor',
                    'name': visit_request.visitor.full_name,
                    'company': visit_request.visitor.company,
                    'purpose': visit_request.purpose,
                    'entry_time': active_log.entry_time.strftime('%I:%M %p'),
                    'exit_time': active_log.exit_time.strftime('%I:%M %p')
                })
            else:
                # Log entry
                visit_log = VisitLog(
                    visit_request_id=visit_request.id,
                    entry_time=ist_now(),
                    guard_entry=current_user.id
                )
                db.session.add(visit_log)
                db.session.commit()
                
                return jsonify({
                    'success': True,
                    'action': 'entry',
                    'person_type': 'visitor',
                    'name': visit_request.visitor.full_name,
                    'company': visit_request.visitor.company,
                    'purpose': visit_request.purpose,
                    'poc': visit_request.poc_name,
                    'entry_time': visit_log.entry_time.strftime('%I:%M %p')
                })
        
        return jsonify({'success': False, 'error': 'Invalid QR code type'}), 400
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/logs')
@login_required
@guard_required
def view_logs():
    # Get today's logs
    today = ist_today()
    logs = VisitLog.query.filter(
        db.func.date(VisitLog.entry_time) == today
    ).order_by(VisitLog.entry_time.desc()).all()
    
    return render_template('guard/logs.html', logs=logs, today=today)

@bp.route('/manual-exit/<int:log_id>', methods=['POST'])
@login_required
@guard_required
def manual_exit(log_id):
    visit_log = VisitLog.query.get_or_404(log_id)
    
    if visit_log.exit_time:
        flash('This entry already has an exit logged', 'error')
        return redirect(url_for('guard.scanner'))
    
    visit_log.exit_time = ist_now()
    visit_log.guard_exit = current_user.id
    visit_log.notes = request.form.get('notes', 'Manual exit by guard')
    
    db.session.commit()
    
    flash('Exit logged successfully', 'success')
    return redirect(url_for('guard.scanner'))
