import secrets
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Optional

from .config import settings
from .logging import get_logger

logger = get_logger(__name__)


def generate_token(length: int = 32) -> str:
    """Generate a cryptographically random URL-safe token."""
    return secrets.token_urlsafe(length)


def send_verification_email(
    email: str,
    username: str,
    token: str,
    frontend_url: Optional[str] = None,
) -> bool:
    """Send email verification link (logs in development if SMTP is unconfigured)."""
    base_url = (frontend_url or settings.frontend_url).rstrip("/")
    verification_link = f"{base_url}/verify?token={token}"

    if not settings.smtp_server or not settings.smtp_user:
        logger.info("[DEV] Verification link generated for %s: %s", email, verification_link)
        return True

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = "Verify Your Email Address"
        msg["From"] = settings.smtp_user
        msg["To"] = email

        html_content = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Welcome to {settings.app_name}!</h2>
                <p>Hi {username},</p>
                <p>Please verify your email address by clicking the button below:</p>
                <p>
                    <a href="{verification_link}" style="background-color: #d97706; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block;">
                        Verify Email
                    </a>
                </p>
                <p>Or copy and paste this link in your browser:</p>
                <p>{verification_link}</p>
                <p>This link will expire in 24 hours.</p>
                <p>If you didn't create this account, please ignore this email.</p>
                <br>
                <p>Best regards,<br>{settings.app_name} Team</p>
            </body>
        </html>
        """

        text_content = (
            f"Welcome to {settings.app_name}!\n\n"
            f"Hi {username},\n\n"
            f"Please verify your email address by visiting:\n{verification_link}\n\n"
            "This link will expire in 24 hours.\n"
        )

        msg.attach(MIMEText(text_content, "plain"))
        msg.attach(MIMEText(html_content, "html"))

        with smtplib.SMTP(settings.smtp_server, settings.smtp_port) as server:
            server.starttls()
            server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(msg)

        return True
    except Exception as exc:
        logger.error("Failed to send verification email to %s: %s", email, exc)
        return False


def send_password_reset_email(
    email: str,
    username: str,
    token: str,
    frontend_url: Optional[str] = None,
) -> bool:
    """Send password reset email (logs in development if SMTP is unconfigured)."""
    base_url = (frontend_url or settings.frontend_url).rstrip("/")
    reset_link = f"{base_url}/reset-password?token={token}"

    if not settings.smtp_server or not settings.smtp_user:
        logger.info("[DEV] Password reset link generated for %s: %s", email, reset_link)
        return True

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = "Password Reset Request"
        msg["From"] = settings.smtp_user
        msg["To"] = email

        html_content = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Password Reset Request</h2>
                <p>Hi {username},</p>
                <p>We received a password reset request for your account. Click below to reset your password:</p>
                <p>
                    <a href="{reset_link}" style="background-color: #d97706; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block;">
                        Reset Password
                    </a>
                </p>
                <p>Or copy and paste this link in your browser:</p>
                <p>{reset_link}</p>
                <p>This link will expire in 1 hour.</p>
                <p>If you didn't request a password reset, please ignore this email.</p>
                <br>
                <p>Best regards,<br>{settings.app_name} Team</p>
            </body>
        </html>
        """

        text_content = (
            "Password Reset Request\n\n"
            f"Hi {username},\n\n"
            f"Visit this link to reset your password:\n{reset_link}\n\n"
            "This link will expire in 1 hour.\n"
        )

        msg.attach(MIMEText(text_content, "plain"))
        msg.attach(MIMEText(html_content, "html"))

        with smtplib.SMTP(settings.smtp_server, settings.smtp_port) as server:
            server.starttls()
            server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(msg)

        return True
    except Exception as exc:
        logger.error("Failed to send password reset email to %s: %s", email, exc)
        return False
