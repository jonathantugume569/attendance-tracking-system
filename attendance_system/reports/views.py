from calendar import monthrange

from django.http import HttpResponse
from openpyxl import Workbook

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from users.models import Person, UserProfile
from attendance.models import Attendance
from facilities.models import Facility


class SuperAdminDownloadReportView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        profile = request.user.userprofile

        if profile.role != "SUPER_ADMIN":
            return Response(
                {"error": "Permission denied"},
                status=403,
            )

        facility_id = request.GET.get("facility")
        month = request.GET.get("month")
        year = request.GET.get("year")

        if not facility_id or not month or not year:

            return Response(
                {
                    "error": "facility, month and year are required."
                },
                status=400,
            )

        try:

            facility = Facility.objects.get(id=facility_id)

        except Facility.DoesNotExist:

            return Response(
                {"error": "Facility not found."},
                status=404,
            )

        month = int(month)
        year = int(year)

        total_days = monthrange(year, month)[1]

        workbook = Workbook()

        sheet = workbook.active

        sheet.title = f"{facility.name} Report"

        headers = ["Employee", "Department"]

        for day in range(1, total_days + 1):
            headers.append(str(day))

        headers.extend([
            "Present",
            "Absent",
            "Leave",
            "Workshop",
        ])

        sheet.append(headers)

        employees = Person.objects.filter(
            facility=facility
        ).order_by("name")

        for employee in employees:

            row = [
                employee.name,
                employee.department,
            ]

            present = 0
            absent = 0
            leave = 0
            workshop = 0

            for day in range(1, total_days + 1):

                attendance = Attendance.objects.filter(
                    person=employee,
                    date__year=year,
                    date__month=month,
                    date__day=day,
                ).first()

                if attendance:

                    if attendance.status == "Present":
                        row.append("✓")
                        present += 1

                    elif attendance.status == "Absent":
                        row.append("✗")
                        absent += 1

                    elif attendance.status == "Leave":
                        row.append("L")
                        leave += 1

                    elif attendance.status == "Workshop":
                        row.append("W")
                        workshop += 1

                    else:
                        row.append("")

                else:

                    row.append("")

            row.extend([
                present,
                absent,
                leave,
                workshop,
            ])

            sheet.append(row)

        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        response[
            "Content-Disposition"
        ] = (
            f'attachment; filename="{facility.name}_{month}_{year}.xlsx"'
        )

        workbook.save(response)

        return response
