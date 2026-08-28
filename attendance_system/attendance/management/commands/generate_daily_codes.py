from datetime import date

from django.core.management.base import BaseCommand

from users.models import Person

from attendance.models import AttendanceCode

from attendance.utils import generate_code

from attendance.email_service import send_attendance_email


class Command(BaseCommand):

    help = "Generate and send attendance codes"

    def handle(self, *args, **kwargs):

        people = Person.objects.all()

        count = 0

        for person in people:

            code = generate_code()

            AttendanceCode.objects.update_or_create(

                person=person,

                date=date.today(),

                defaults={

                    'code': code,

                    'used': False

                }

            )

            send_attendance_email(

                person.email,

                person.name,

                code

            )

            count += 1

        self.stdout.write(

            self.style.SUCCESS(

                f'{count} attendance codes sent.'

            )

        )