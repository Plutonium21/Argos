import smtplib
from email.message import EmailMessage

def send_email(cfg, subject, body):
    email_cfg = cfg["email"]

    sender = email_cfg["sender_email"]
    password = email_cfg["sender_password"]
    recipients = email_cfg["recipients"]

    if isinstance(recipients, str):
        recipients = [recipients]

    msg = EmailMessage()
    msg.set_content(body)
    msg["Subject"] = subject
    msg["From"] = f"Argos <{sender}>"
    msg["To"] = ", ".join(recipients)

    with smtplib.SMTP(email_cfg["smtp_server"], email_cfg["smtp_port"], timeout=20) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(sender, password)
        server.send_message(msg)
