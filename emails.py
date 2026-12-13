import os
import ssl
import smtplib
import mimetypes
from pathlib import Path
from email.message import EmailMessage
from typing import List, Optional
from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(__file__).with_name(".env"))


class EmailSender:
    def __init__(self, smtp_server: str, port: int, username: str, password: str, use_tls: bool = True):
        if not username or not password:
            raise ValueError("SMTP username or password is missing. Check your .env file.")
        self.smtp_server = smtp_server
        self.port = port
        self.username = username.strip()
        self.password = password.strip()
        self.use_tls = use_tls

    def send_email(
        self,
        subject: str,
        body: str,
        to_emails: List[str] | str,
        from_email: Optional[str] = None,
        attachments: Optional[List[str]] = None,
    ) -> None:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = from_email or self.username
        msg["To"] = ", ".join(to_emails) if isinstance(to_emails, list) else to_emails
        msg.set_content(body)

        if attachments:
            for file_path in attachments:
                if not os.path.isfile(file_path):
                    raise FileNotFoundError(f"Attachment not found: {file_path}")

                mime_type, _ = mimetypes.guess_type(file_path)
                mime_type = mime_type or "application/octet-stream"
                maintype, subtype = mime_type.split("/", 1)

                with open(file_path, "rb") as f:
                    msg.add_attachment(
                        f.read(),
                        maintype=maintype,
                        subtype=subtype,
                        filename=os.path.basename(file_path),
                    )

        context = ssl.create_default_context()

        if self.use_tls:
            with smtplib.SMTP(self.smtp_server, self.port, timeout=30) as smtp:
                smtp.ehlo()
                smtp.starttls(context=context)
                smtp.ehlo()
                smtp.login(self.username, self.password)
                smtp.send_message(msg)
        else:
            with smtplib.SMTP_SSL(self.smtp_server, self.port, context=context, timeout=30) as smtp:
                smtp.login(self.username, self.password)
                smtp.send_message(msg)


if __name__ == "__main__":
    email_sender = EmailSender(
        smtp_server="smtp.gmail.com",
        port=587,
        username=os.getenv("CB_EMAIL"),
        password=os.getenv("CB_EMAIL_PWD"),
        use_tls=True,
    )
    email_sender.send_email(
        subject="Test Email",
        body="This is a test email.",
        to_emails=["srrijjit100@gmail.com"],
    )
    print("Email sent successfully.")