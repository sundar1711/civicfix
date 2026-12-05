import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
load_dotenv(env_path)

SMTP_SERVER = os.environ.get("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", 587))
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")
SMTP_FROM = os.environ.get("SMTP_FROM", "complaints@vhnsnc.edu.in")

class EmailService:
    def __init__(self):
        self.enabled = bool(SMTP_USER and SMTP_PASSWORD)

    def _send_email(self, to_email, subject, html_content, attachment_data=None, attachment_filename=None):
        if not self.enabled:
            print(f"\n[Email Dispatcher (Simulation Mode - Set SMTP_USER/PASSWORD in .env to send real emails)]")
            print(f"To: {to_email}")
            print(f"Subject: {subject}")
            print(f"Body preview:\n{html_content[:300]}...\n")
            return True

        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"VHNSNC Complaint Portal <{SMTP_FROM}>"
            msg['To'] = to_email

            part = MIMEText(html_content, 'html', 'utf-8')
            msg.attach(part)

            if attachment_data and attachment_filename:
                att_part = MIMEBase('application', 'octet-stream')
                att_part.set_payload(attachment_data.encode('utf-8') if isinstance(attachment_data, str) else attachment_data)
                encoders.encode_base64(att_part)
                att_part.add_header('Content-Disposition', f'attachment; filename="{attachment_filename}"')
                msg.attach(att_part)

            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                server.starttls()
                server.login(SMTP_USER, SMTP_PASSWORD)
                server.sendmail(SMTP_FROM, [to_email], msg.as_string())
            print(f"[Email Dispatcher] Email sent successfully to {to_email}")
            return True
        except Exception as e:
            print(f"[Email Dispatcher] Failed to send email to {to_email}: {e}")
            return False

    def send_submission_confirmation(self, user_email, user_name, complaint_id, title, category, priority, target_time_str):
        subject = f"Complaint Registered [Ticket #{complaint_id}] - VHNSNC Complaint Portal"
        html = self._get_template_html(
            title=f"Complaint Registered #{complaint_id}",
            header_color="#8b5cf6",
            user_name=user_name,
            content=f"""
            <p>Your complaint has been successfully registered and assigned to our maintenance queue.</p>
            <div class="field-group">
                <div class="field-label">Ticket Reference</div>
                <div class="field-val">#{complaint_id} - {title}</div>
            </div>
            <div class="field-group">
                <div class="field-label">Category & Priority</div>
                <div class="field-val">{category} | <span class="badge">{priority}</span></div>
            </div>
            <div class="field-group">
                <div class="field-label">Target SLA Resolution Time</div>
                <div class="field-val" style="color:#a78bfa;">{target_time_str}</div>
            </div>
            <p>We will keep you updated as work progresses.</p>
            """
        )
        return self._send_email(user_email, subject, html)

    def send_status_update(self, user_email, user_name, complaint_id, title, status_text, staff_name=None):
        subject = f"Status Update [{status_text}] for Ticket #{complaint_id} - VHNSNC Portal"
        color = "#10b981" if "Resolved" in status_text else "#f59e0b"
        html = self._get_template_html(
            title=f"Complaint Status: {status_text}",
            header_color=color,
            user_name=user_name,
            content=f"""
            <p>The status of your campus complaint <strong>#{complaint_id}</strong> has been updated to <strong>{status_text}</strong>.</p>
            <div class="field-group">
                <div class="field-label">Complaint Title</div>
                <div class="field-val">{title}</div>
            </div>
            <div class="field-group">
                <div class="field-label">Current Status</div>
                <div class="field-val" style="color:{color}; font-weight:bold;">{status_text}</div>
            </div>
            {f'<div class="field-group"><div class="field-label">Technician</div><div class="field-val">{staff_name}</div></div>' if staff_name else ''}
            """
        )
        return self._send_email(user_email, subject, html)

    def send_staff_reassignment_alert(self, user_email, user_name, complaint_id, title, new_staff_name, reason):
        subject = f"Technician Reassigned for Ticket #{complaint_id} - VHNSNC Portal"
        html = self._get_template_html(
            title=f"Technician Reassigned #{complaint_id}",
            header_color="#3b82f6",
            user_name=user_name,
            content=f"""
            <p>Your complaint <strong>#{complaint_id}</strong> has been reassigned to a new maintenance technician.</p>
            <div class="field-group">
                <div class="field-label">New Technician</div>
                <div class="field-val" style="color:#3b82f6;">{new_staff_name}</div>
            </div>
            <div class="field-group">
                <div class="field-label">Reassignment Rationale</div>
                <div class="field-val">{reason}</div>
            </div>
            """
        )
        return self._send_email(user_email, subject, html)

    def send_confirmation_request(self, user_email, user_name, user_id, complaint_id, title):
        subject = f"Action Required: Confirm Resolution of Ticket #{complaint_id} - VHNSNC Portal"
        html = self._get_template_html(
            title=f"Please Confirm Issue Resolution",
            header_color="#10b981",
            user_name=user_name,
            content=f"""
            <p>Our maintenance technician has marked your complaint <strong>#{complaint_id} ({title})</strong> as resolved.</p>
            <p>Please log in to the <strong>VHNSNC Complaint Portal</strong> to confirm whether the issue was resolved to your satisfaction and provide your star rating feedback.</p>
            <div class="field-group" style="text-align:center; background:#10b98122; border-left:4px solid #10b981;">
                <div class="field-val" style="color:#10b981;">Status: Waiting for Your Confirmation</div>
            </div>
            """
        )
        return self._send_email(user_email, subject, html)

    def send_forward_report(self, recipient_email, report_csv_text, report_title="VHNSNC Maintenance Summary Report"):
        subject = f"Exported Maintenance Report - {report_title}"
        html = f"""
        <html>
        <body style="font-family:sans-serif; background:#0d0b14; color:#e2e8f0; padding:20px;">
          <h2 style="color:#8b5cf6;">VHNSNC Campus Maintenance Operations Report</h2>
          <p>Please find attached the official CSV export report requested from the VHNSNC Complaint Portal.</p>
          <hr style="border-color:#2e1065;">
          <p style="font-size:12px; color:#94a3b8;">Virudhunagar Hindu Nadars' Senthikumara Nadar College</p>
        </body>
        </html>
        """
        return self._send_email(recipient_email, subject, html, attachment_data=report_csv_text, attachment_filename="VHNSNC_Maintenance_Report.csv")

    def _get_template_html(self, title, header_color, user_name, content):
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
          <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #000000; color: #e2e8f0; margin: 0; padding: 20px; }}
            .card {{ max-width: 600px; margin: 0 auto; background: #0d0b14; border: 1px solid {header_color}; border-radius: 12px; padding: 30px; box-shadow: 0 10px 30px rgba(139, 92, 246, 0.15); }}
            .header {{ text-align: center; border-bottom: 2px solid {header_color}; padding-bottom: 15px; margin-bottom: 20px; }}
            .title {{ color: {header_color}; font-size: 20px; font-weight: bold; margin: 0; }}
            .sub {{ color: #94a3b8; font-size: 13px; margin-top: 4px; }}
            .badge {{ display: inline-block; padding: 4px 10px; border-radius: 12px; font-size: 11px; font-weight: bold; background: #7c3aed; color: #fff; }}
            .field-group {{ margin: 12px 0; background: #171324; padding: 12px; border-radius: 8px; border-left: 4px solid {header_color}; }}
            .field-label {{ font-size: 11px; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.5px; }}
            .field-val {{ font-size: 14px; color: #f8fafc; font-weight: 600; margin-top: 3px; }}
            .footer {{ text-align: center; font-size: 11px; color: #64748b; margin-top: 25px; border-top: 1px solid #1e1b2e; padding-top: 12px; }}
          </style>
        </head>
        <body>
          <div class="card">
            <div class="header">
              <h1 class="title">{title}</h1>
              <p class="sub">Virudhunagar Hindu Nadars' Senthikumara Nadar College</p>
            </div>
            
            <p>Dear <strong>{user_name}</strong>,</p>
            {content}

            <div class="footer">
              VHNSNC Campus Maintenance Department &bull; Virudhunagar
            </div>
          </div>
        </body>
        </html>
        """

email_service = EmailService()
