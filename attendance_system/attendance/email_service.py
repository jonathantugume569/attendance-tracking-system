from django.core.mail import send_mail

from django.conf import settings


def send_attendance_email(

    email,

    name,

    code

):

    subject = 'Attendance Verification Code'

    message = f'''

Hello {name},

Your attendance code for today is:

{code}

Show this code to the administrator when you arrive at work.

'''

    send_mail(

        subject,

        message,

        settings.EMAIL_HOST_USER,

        [email],

        fail_silently=False

    )