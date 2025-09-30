from django.core.mail import send_mail
from django.conf import settings


def send_email_code(email, code):
    """
    Email orqali OTP yoki boshqa xabar yuborish
    """
    subject = "Tasdiqlash kodi"
    message = f"Sizning OTP kodingiz: {code}"
    from_email = settings.DEFAULT_FROM_EMAIL
    recipient_list = [email]

    send_mail(subject, message, from_email, recipient_list)
