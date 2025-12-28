from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash
from models import Visitor, VisitRequest, Document, User
from app import db
import os
from datetime import datetime
from utils.time_utils import ist_now

bp = Blueprint('visitor', __name__, url_prefix='/visitor')

ALLOWED_EXTENSIONS = {'pdf', 'jpg', 'jpeg', 'png'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # Create user account
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'error')
            return redirect(url_for('visitor.register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return redirect(url_for('visitor.register'))
        
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            role='visitor'
        )
        db.session.add(user)
        db.session.flush()
        
        # Create visitor profile
        visitor = Visitor(
            user_id=user.id,
            full_name=request.form.get('full_name'),
            company=request.form.get('company'),
            phone=request.form.get('phone'),
            email=email,
            visitor_type=request.form.get('visitor_type')
        )
        db.session.add(visitor)
        db.session.commit()
        
        flash('Registration successful! Please login and submit a visit request.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('visitor/register.html')

@bp.route('/new-request', methods=['GET', 'POST'])
@login_required
def new_request():
    if current_user.role != 'visitor':
        flash('Only visitors can submit visit requests', 'error')
        return redirect(url_for('dashboard.dashboard'))
    
    visitor = Visitor.query.filter_by(user_id=current_user.id).first()
    
    existing_documents = Document.query.filter_by(visitor_id=visitor.id).all()
    has_previous_docs = len(existing_documents) > 0
    
    if request.method == 'POST':
        use_old_documents = request.form.get('use_old_documents') == 'yes'
        
        document_types = ['poc_id', 'vehicle_fitness', 'license', 'insurance']
        
        if not use_old_documents or not has_previous_docs:
            missing_docs = []
            
            for doc_type in document_types:
                if doc_type not in request.files or not request.files[doc_type].filename:
                    missing_docs.append(doc_type.replace('_', ' ').title())
            
            if missing_docs:
                flash(f'Please upload all mandatory documents: {", ".join(missing_docs)}', 'error')
                return render_template('visitor/new_request.html', 
                                     visitor=visitor, 
                                     datetime=datetime,
                                     has_previous_docs=has_previous_docs,
                                     existing_documents=existing_documents)
        
        # Create visit request
        visit_request = VisitRequest(
            visitor_id=visitor.id,
            purpose=request.form.get('purpose'),
            visit_date=datetime.strptime(request.form.get('visit_date'), '%Y-%m-%d').date(),
            visit_time=datetime.strptime(request.form.get('visit_time'), '%H:%M').time(),
            poc_name=request.form.get('poc_name'),
            poc_department=request.form.get('poc_department'),
            poc_phone=request.form.get('poc_phone'),
            vehicle_number=request.form.get('vehicle_number'),
            status='pending'
        )
        db.session.add(visit_request)
        db.session.flush()
        
        if not use_old_documents or not has_previous_docs:
            upload_folder = current_app.config['UPLOAD_FOLDER']
            uploaded_count = 0
            
            for doc_type in document_types:
                if doc_type in request.files:
                    file = request.files[doc_type]
                    if file and file.filename and allowed_file(file.filename):
                        old_doc = Document.query.filter_by(
                            visitor_id=visitor.id,
                            document_type=doc_type
                        ).first()
                        
                        if old_doc:
                            # Delete old file from filesystem
                            if os.path.exists(old_doc.file_path):
                                os.remove(old_doc.file_path)
                            # Delete old database record
                            db.session.delete(old_doc)
                        
                        # Save new document
                        filename = secure_filename(f"{visitor.id}_{doc_type}_{ist_now().strftime('%Y%m%d%H%M%S')}_{file.filename}")
                        filepath = os.path.join(upload_folder, filename)
                        file.save(filepath)
                        
                        document = Document(
                            visitor_id=visitor.id,
                            document_type=doc_type,
                            file_path=filepath,
                            original_filename=file.filename
                        )
                        db.session.add(document)
                        uploaded_count += 1
            
            db.session.commit()
            flash(f'Visit request submitted successfully with {uploaded_count} new documents! Awaiting admin approval.', 'success')
        else:
            db.session.commit()
            flash('Visit request submitted successfully using your previous documents! Awaiting admin approval.', 'success')
        
        return redirect(url_for('visitor.my_requests'))
    
    return render_template('visitor/new_request.html', 
                         visitor=visitor, 
                         datetime=datetime,
                         has_previous_docs=has_previous_docs,
                         existing_documents=existing_documents)

@bp.route('/my-requests')
@login_required
def my_requests():
    if current_user.role != 'visitor':
        flash('Unauthorized access', 'error')
        return redirect(url_for('dashboard.dashboard'))
    
    visitor = Visitor.query.filter_by(user_id=current_user.id).first()
    requests = VisitRequest.query.filter_by(visitor_id=visitor.id).order_by(VisitRequest.created_at.desc()).all()
    
    return render_template('visitor/my_requests.html', requests=requests, visitor=visitor)

@bp.route('/request/<int:request_id>')
@login_required
def view_request(request_id):
    visit_request = VisitRequest.query.get_or_404(request_id)
    
    # Check authorization
    if current_user.role == 'visitor':
        visitor = Visitor.query.filter_by(user_id=current_user.id).first()
        if visit_request.visitor_id != visitor.id:
            flash('Unauthorized access', 'error')
            return redirect(url_for('dashboard.dashboard'))
    elif current_user.role not in ['admin', 'guard']:
        flash('Unauthorized access', 'error')
        return redirect(url_for('dashboard.dashboard'))
    
    documents = Document.query.filter_by(visitor_id=visit_request.visitor_id).all()
    
    return render_template('visitor/view_request.html', request=visit_request, documents=documents)
