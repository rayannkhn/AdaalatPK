import os
from io import BytesIO
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Attachment, FileContent, FileName, FileType, Disposition
from app.config import settings
from app.services.rti_generator import generate_rti_pdf, get_authority_for_province


def _send_email(to_email: str, subject: str, html: str, from_email: str = "noreply@adaaltpk.org",
                bcc: str = None, attachment: BytesIO = None, attachment_filename: str = None):
    if not settings.SENDGRID_API_KEY:
        print("SendGrid API key not configured. Skipping email.")
        return None

    message = Mail(
        from_email=from_email,
        to_emails=to_email,
        subject=subject,
        html_content=html,
    )
    if bcc:
        message.add_bcc(bcc)
    if attachment and attachment_filename:
        import base64
        attachment.seek(0)
        encoded = base64.b64encode(attachment.read()).decode()
        message.attachment = Attachment(
            FileContent(encoded),
            FileName(attachment_filename),
            FileType("application/pdf"),
            Disposition("attachment"),
        )
    try:
        sg = SendGridAPIClient(settings.SENDGRID_API_KEY)
        response = sg.send(message)
        print(f"Email sent to {to_email}: status {response.status_code}")
        return response.status_code
    except Exception as e:
        print(f"Failed to send email to {to_email}: {e}")
        return None


def send_rti_email(requester_name: str, requester_email: str, case_title: str, case_number: str,
                   province: str, authority_type: str = "police", rti_id: str = None):
    authority_name, authority_email = get_authority_for_province(province, authority_type)
    pdf_buffer = generate_rti_pdf(requester_name, requester_email, case_title, {}, province, authority_type)

    subject = f"RTI Request — Case #{case_number or 'Unknown'} — AdaaltPK"
    html = f"""
    <div style="font-family: Inter, Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #0A0A0A; color: #F0F0F0; padding: 32px;">
        <h1 style="font-family: 'Playfair Display', serif; color: #F0F0F0; font-size: 24px;">عدالت PK</h1>
        <p style="color: #C0392B; font-size: 14px;">Right to Information Request</p>
        <hr style="border-color: #2A2A2A;" />
        <p>Dear {authority_name},</p>
        <p>Please find attached an RTI request regarding case: <strong>{case_title}</strong>.</p>
        <p>This request is submitted under the Right to Information Act. A response is requested within 14 days.</p>
        <hr style="border-color: #2A2A2A; margin-top: 24px;" />
        <p style="color: #9B9B9B; font-size: 12px;">AdaaltPK — Justice That Doesn't Forget</p>
    </div>
    """

    _send_email(
        to_email=authority_email,
        subject=subject,
        html=html,
        bcc=requester_email,
        attachment=pdf_buffer,
        attachment_filename=f"rti_{rti_id or 'request'}.pdf",
    )
    return {"authority_name": authority_name, "authority_email": authority_email}


def send_case_update_email(to_email: str, case_title: str, old_status: str, new_status: str, case_url: str):
    html = f"""
    <div style="font-family: Inter, Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #0A0A0A; color: #F0F0F0; padding: 32px;">
        <h1 style="font-family: 'Playfair Display', serif; color: #F0F0F0; font-size: 24px;">عدالت PK</h1>
        <p style="color: #C0392B; font-size: 14px;">Case Update Notification</p>
        <hr style="border-color: #2A2A2A;" />
        <h2 style="font-size: 20px; margin-top: 20px;">{case_title}</h2>
        <p>Status changed from <strong>{old_status}</strong> to <strong style="color: #C0392B;">{new_status}</strong></p>
        <a href="{case_url}" style="display: inline-block; background: #C0392B; color: #F0F0F0; padding: 12px 24px; text-decoration: none; border-radius: 4px; margin-top: 12px;">View Case</a>
        <hr style="border-color: #2A2A2A; margin-top: 24px;" />
        <p style="color: #9B9B9B; font-size: 12px;">
            You are receiving this because you subscribed to case updates on AdaaltPK.
            <br/><a href="{case_url}?unsubscribe=1" style="color: #9B9B9B;">Unsubscribe</a>
        </p>
    </div>
    """
    _send_email(
        to_email=to_email,
        subject=f"Update: {case_title} — Status Changed to {new_status}",
        html=html,
    )


def send_subscription_confirmation(to_email: str, case_title: str, case_url: str):
    html = f"""
    <div style="font-family: Inter, Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #0A0A0A; color: #F0F0F0; padding: 32px;">
        <h1 style="font-family: 'Playfair Display', serif; color: #F0F0F0; font-size: 24px;">عدالت PK</h1>
        <p style="color: #C0392B; font-size: 14px;">Subscription Confirmed</p>
        <hr style="border-color: #2A2A2A;" />
        <p>You are now following <strong>{case_title}</strong>.</p>
        <p>You will receive email updates when the case status changes.</p>
        <a href="{case_url}" style="display: inline-block; background: #C0392B; color: #F0F0F0; padding: 12px 24px; text-decoration: none; border-radius: 4px; margin-top: 12px;">View Case</a>
        <hr style="border-color: #2A2A2A; margin-top: 24px;" />
        <p style="color: #9B9B9B; font-size: 12px;">You can unsubscribe at any time from the case page.</p>
    </div>
    """
    _send_email(
        to_email=to_email,
        subject=f"Confirmed: You're following {case_title}",
        html=html,
    )
