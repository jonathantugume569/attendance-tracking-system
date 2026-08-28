from calendar import monthrange
from pathlib import Path

from django.core.management.base import BaseCommand
from django.utils import timezone

from openpyxl import Workbook

from attendance.models import Attendance
from users.models import Person


class Command(BaseCommand):

    help = "Generate monthly attendance report"

    def handle(self, *args, **kwargs):

        today = timezone.localdate()

        year = today.year
        month = today.month

        total_days = monthrange(year, month)[1]

        workbook = Workbook()
        sheet = workbook.active

        sheet.title = f"{today.strftime('%B')} Attendance"

        # Header row
        headers = ["Worker"]

        for day in range(1, total_days + 1):
            headers.append(day)

        # Add total columns
        headers.extend([
            "✓ Total",
            "✗ Total",
            "L Total",
            "R Total",
        ])

        sheet.append(headers)

        # Worker rows
        workers = Person.objects.all()

        for worker in workers:

            row = [worker.name]

            # Counters
            present_count = 0
            absent_count = 0
            leave_count = 0
            workshop_count = 0

            for day in range(1, total_days + 1):

                attendance = Attendance.objects.filter(
                    person=worker,
                    date__year=year,
                    date__month=month,
                    date__day=day
                ).first()

                if attendance:

                    if attendance.status == "Present":
                        row.append("✓")
                        present_count += 1

                    elif attendance.status == "Absent":
                        row.append("✗")
                        absent_count += 1

                    elif attendance.status == "Leave":
                        row.append("L")
                        leave_count += 1

                    elif attendance.status == "Workshop":
                        row.append("R")
                        workshop_count += 1

                    else:
                        row.append("")

                else:
                    row.append("")

            # Add totals to end of row
            row.extend([
                present_count,
                absent_count,
                leave_count,
                workshop_count,
            ])

            sheet.append(row)

        # Create reports folder
        reports_folder = Path("reports")
        reports_folder.mkdir(exist_ok=True)

        filename = reports_folder / f"attendance_{year}_{month}.xlsx"

        workbook.save(filename)

        self.stdout.write(
            self.style.SUCCESS(
                f"Report generated: {filename}"
            )
        )