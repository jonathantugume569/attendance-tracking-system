from django.core.management.base import BaseCommand
from django.utils import timezone

from attendance.models import Attendance
from users.models import Person


class Command(BaseCommand):

    help = "Mark absent users who never checked in today"

    def handle(self, *args, **kwargs):

        today = timezone.localdate()

        all_people = Person.objects.all()

        count = 0

        for person in all_people:

            exists = Attendance.objects.filter(
                person=person,
                date=today
            ).exists()

            if not exists:
                Attendance.objects.create(
                    person=person,
                    date=today,
                    status="Absent"
                )
                count += 1

        self.stdout.write(self.style.SUCCESS(
            f"{count} people marked as absent"
        ))