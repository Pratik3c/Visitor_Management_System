from flask_mail import Message
from flask import current_app
import base64, sys

def get_mail_instance():
    from app import mail
    return mail

def send_qr_email(recipient_email, recipient_name, qr_code_bytes, visit_date, purpose):
    """Send QR code email with attached PNG file"""
    try:
        from app import app
        with app.app_context():
            mail = get_mail_instance()

            # --- Ensure qr_code_bytes is raw bytes ---
            if isinstance(qr_code_bytes, str):
                qr_image_data = qr_code_bytes.split(',')[1] if ',' in qr_code_bytes else qr_code_bytes
                qr_image_bytes = base64.b64decode(qr_image_data)
            else:
                qr_image_bytes = qr_code_bytes

            if not qr_image_bytes:
                raise ValueError("QR image data is empty, cannot send email")

            # --- Email body ---
            html_body = f"""
            <html>
              <body>
                <h2>Factory Visit Approved</h2>
                <p>Dear {recipient_name},</p>
                <p>Your visit request has been approved. Please find the QR code attached.</p>
                <p><b>Visit Date:</b> {visit_date}<br>
                   <b>Purpose:</b> {purpose}</p>
                <p><i>Present this QR code at the gate.</i></p>
              </body>
            </html>
            """

            # --- Build message ---
            msg = Message(
                subject="Your Factory Visit QR Code",
                recipients=[recipient_email],
                html=html_body,
                sender=current_app.config.get("MAIL_DEFAULT_SENDER"),
            )

            # ✅ Attach QR as file (this avoids NoneType errors)
            msg.attach(
                filename="qr_code.png",
                content_type="image/png",
                data=qr_image_bytes,
                disposition="attachment"
            )

            mail.send(msg)
            print(f"[v1] Email with QR sent successfully to {recipient_email}")
            return True

    except Exception as e:
        import traceback
        print(f"[v1] Email sending failed: {e}", file=sys.stderr)
        traceback.print_exc()
        return False
