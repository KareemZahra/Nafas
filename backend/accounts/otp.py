import secrets
from datetime import timedelta

from django.contrib.auth.hashers import check_password, make_password
from django.core.mail import send_mail
from django.utils import timezone

from .models import OTPCode

OTP_LIFETIME_MINUTES = 10
OTP_MAX_ATTEMPTS = 3
OTP_RESEND_SECONDS = 60


class OTPError(Exception):
    pass


def send_otp(user):
    now = timezone.now()
    last = OTPCode.objects.filter(user=user).order_by("-created_at").first()
    if last and (now - last.created_at).total_seconds() < OTP_RESEND_SECONDS:
        raise OTPError("Please wait before requesting a new code.")

    OTPCode.objects.filter(user=user, used_at__isnull=True).update(used_at=now)

    code = f"{secrets.randbelow(1000000):06d}"
    OTPCode.objects.create(
        user=user,
        code_hash=make_password(code),
        expires_at=now + timedelta(minutes=OTP_LIFETIME_MINUTES),
    )
    send_mail(
        subject="Nafas verification code",
        message=f"Your verification code is {code}. It expires in {OTP_LIFETIME_MINUTES} minutes.",
        from_email=None,
        recipient_list=[user.email],
    )


def verify_otp(user, code):
    otp = OTPCode.objects.filter(user=user, used_at__isnull=True).order_by("-created_at").first()
    if otp is None:
        raise OTPError("No active code. Request a new one.")
    if otp.expires_at < timezone.now():
        raise OTPError("The code has expired.")
    if otp.attempts >= OTP_MAX_ATTEMPTS:
        raise OTPError("Too many attempts. Request a new code.")
    if not check_password(code, otp.code_hash):
        otp.attempts += 1
        otp.save(update_fields=["attempts"])
        raise OTPError("Invalid code.")

    otp.used_at = timezone.now()
    otp.save(update_fields=["used_at"])
    user.is_email_verified = True
    user.save(update_fields=["is_email_verified"])