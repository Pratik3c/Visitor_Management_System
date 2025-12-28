import qrcode
import io
import base64
from datetime import datetime, timedelta
import secrets
import json
from utils.time_utils import ist_now

def generate_static_qr(employee_id, employee_name):
    """Generate static QR code for employees with own car"""
    qr_data = {
        'type': 'employee',
        'employee_id': employee_id,
        'name': employee_name,
        'static': True
    }
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(json.dumps(qr_data))
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to base64
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode()
    
    return f"data:image/png;base64,{img_base64}"

def generate_dynamic_qr(visit_request_id, visitor_name, visit_date, validity_hours=24):
    """Generate dynamic QR code for visitors with time limit"""
    token = secrets.token_urlsafe(32)
    expires_at = ist_now() + timedelta(hours=validity_hours)
    
    qr_data = {
        'type': 'visitor',
        'token': token,
        'visit_request_id': visit_request_id,
        'visitor_name': visitor_name,
        'visit_date': visit_date.isoformat(),
        'expires_at': expires_at.isoformat(),
        'dynamic': True
    }
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(json.dumps(qr_data))
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to base64
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode()
    
    return f"data:image/png;base64,{img_base64}", token, expires_at

def verify_qr_code(qr_data_str):
    """Verify QR code and return validation result"""
    try:
        qr_data = json.loads(qr_data_str)
        
        if qr_data.get('type') == 'employee' and qr_data.get('static'):
            return {
                'valid': True,
                'type': 'employee',
                'employee_id': qr_data.get('employee_id'),
                'name': qr_data.get('name')
            }
        
        elif qr_data.get('type') == 'visitor' and qr_data.get('dynamic'):
            expires_at = datetime.fromisoformat(qr_data.get('expires_at'))
            
            if ist_now() > expires_at:
                return {
                    'valid': False,
                    'error': 'QR code has expired'
                }
            
            return {
                'valid': True,
                'type': 'visitor',
                'token': qr_data.get('token'),
                'visit_request_id': qr_data.get('visit_request_id'),
                'visitor_name': qr_data.get('visitor_name'),
                'visit_date': qr_data.get('visit_date')
            }
        
        return {
            'valid': False,
            'error': 'Invalid QR code format'
        }
    
    except Exception as e:
        return {
            'valid': False,
            'error': f'QR code verification failed: {str(e)}'
        }
