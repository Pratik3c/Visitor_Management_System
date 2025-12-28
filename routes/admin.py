from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, send_file
from flask_login import login_required, current_user
from models import VisitRequest, Visitor, Document
from app import db
from utils.qr_generator import generate_dynamic_qr
from utils.email_sender import send_qr_email
from datetime import datetime
import os
import io
import base64
from utils.time_utils import ist_now

bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    """Decorator to require admin role"""
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Admin access required', 'error')
            return redirect(url_for('dashboard.dashboard'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@bp.route('/pending-requests')
@login_required
@admin_required
def pending_requests():
    pending = VisitRequest.query.filter_by(status='pending').order_by(VisitRequest.created_at.desc()).all()
    approved = VisitRequest.query.filter_by(status='approved').order_by(VisitRequest.approved_at.desc()).limit(10).all()
    rejected = VisitRequest.query.filter_by(status='rejected').order_by(VisitRequest.approved_at.desc()).limit(10).all()
    
    return render_template('admin/pending_requests.html', 
                         pending=pending, 
                         approved=approved, 
                         rejected=rejected)

@bp.route('/request/<int:request_id>/review')
@login_required
@admin_required
def review_request(request_id):
    visit_request = VisitRequest.query.get_or_404(request_id)
    documents = Document.query.filter_by(visitor_id=visit_request.visitor_id).all()
    
    return render_template('admin/review_request.html', 
                         request=visit_request, 
                         documents=documents)

@bp.route('/request/<int:request_id>/approve', methods=['POST'])
@login_required
@admin_required
def approve_request(request_id):
    visit_request = VisitRequest.query.get_or_404(request_id)
    
    if visit_request.status != 'pending':
        flash('This request has already been processed', 'error')
        return redirect(url_for('admin.pending_requests'))
    
    try:
        qr_code, token, expires_at = generate_dynamic_qr(
            visit_request.id,
            visit_request.visitor.full_name,
            visit_request.visit_date
        )
        
        visit_request.status = 'approved'
        visit_request.dynamic_qr_code = qr_code
        visit_request.qr_token = token
        visit_request.qr_expires_at = expires_at
        visit_request.approved_by = current_user.id
        visit_request.approved_at = ist_now()
        
        db.session.commit()
        
        email_sent = send_qr_email(
            visit_request.visitor.email,
            visit_request.visitor.full_name,
            qr_code,
            visit_request.visit_date.strftime('%B %d, %Y'),
            visit_request.purpose
        )
        
        if email_sent:
            flash(f'Visit request approved! QR code sent to {visit_request.visitor.email}', 'success')
        else:
            flash('Visit request approved! QR code generated but email sending failed. Please check email configuration.', 'warning')
        
        return redirect(url_for('admin.pending_requests'))
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error approving request: {str(e)}', 'error')
        return redirect(url_for('admin.pending_requests'))

@bp.route('/request/<int:request_id>/reject', methods=['POST'])
@login_required
@admin_required
def reject_request(request_id):
    visit_request = VisitRequest.query.get_or_404(request_id)
    
    if visit_request.status != 'pending':
        flash('This request has already been processed', 'error')
        return redirect(url_for('admin.pending_requests'))
    
    rejection_reason = request.form.get('rejection_reason', 'No reason provided')
    
    visit_request.status = 'rejected'
    visit_request.rejection_reason = rejection_reason
    visit_request.approved_by = current_user.id
    visit_request.approved_at = ist_now()
    
    db.session.commit()
    
    flash('Visit request rejected', 'success')
    return redirect(url_for('admin.pending_requests'))

@bp.route('/statistics')
@login_required
@admin_required
def statistics():
    total_requests = VisitRequest.query.count()
    pending_count = VisitRequest.query.filter_by(status='pending').count()
    approved_count = VisitRequest.query.filter_by(status='approved').count()
    rejected_count = VisitRequest.query.filter_by(status='rejected').count()
    
    recent_requests = VisitRequest.query.order_by(VisitRequest.created_at.desc()).limit(20).all()
    
    return render_template('admin/statistics.html',
                         total_requests=total_requests,
                         pending_count=pending_count,
                         approved_count=approved_count,
                         rejected_count=rejected_count,
                         recent_requests=recent_requests)

@bp.route('/document/<int:document_id>/view')
@login_required
@admin_required
def view_document(document_id):
    """View or download a document"""
    document = Document.query.get_or_404(document_id)
    
    # Check if file exists
    if not os.path.exists(document.file_path):
        flash('Document file not found', 'error')
        return redirect(url_for('admin.pending_requests'))
    
    # Determine mimetype based on file extension
    file_ext = document.original_filename.rsplit('.', 1)[1].lower()
    mimetype_map = {
        'pdf': 'application/pdf',
        'jpg': 'image/jpeg',
        'jpeg': 'image/jpeg',
        'png': 'image/png'
    }
    mimetype = mimetype_map.get(file_ext, 'application/octet-stream')
    
    # Send file for viewing in browser
    return send_file(
        document.file_path,
        mimetype=mimetype,
        as_attachment=False,
        download_name=document.original_filename
    )

@bp.route('/document/<int:document_id>/download')
@login_required
@admin_required
def download_document(document_id):
    """Download a document"""
    document = Document.query.get_or_404(document_id)
    
    # Check if file exists
    if not os.path.exists(document.file_path):
        flash('Document file not found', 'error')
        return redirect(url_for('admin.pending_requests'))
    
    # Send file as download
    return send_file(
        document.file_path,
        as_attachment=True,
        download_name=document.original_filename
    )
