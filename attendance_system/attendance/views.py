from django.utils import timezone
from django.db import transaction
from django.http import HttpResponse
from calendar import monthrange
from datetime import timedelta
from openpyxl import Workbook
import traceback

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated

from users.models import Person
from .models import Attendance, AttendanceCode
from .serializers import AttendanceSerializer
from .utils import generate_code
from .email_service import send_attendance_email


# ==========================================================
# Helper Function
# ==========================================================

def get_facility_filter(request):
    """
    Returns the logged in user's profile.
    """
    return request.user.userprofile


# ==========================================================
# VERIFY ATTENDANCE CODE
# ==========================================================

class VerifyAttendanceCodeView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        code = request.data.get("code")

        if not code:
            return Response(
                {"error": "Attendance code is required."},
                status=400
            )

        today = timezone.localdate()

        profile = get_facility_filter(request)

        attendance_codes = AttendanceCode.objects.select_related("person")

        if profile.role != "SUPER_ADMIN":
            attendance_codes = attendance_codes.filter(
                person__facility=profile.facility
            )

        try:
            attendance_code = attendance_codes.get(
                code=code,
                date=today,
                used=False
            )

        except AttendanceCode.DoesNotExist:

            return Response(
                {"error": "Invalid or already used attendance code."},
                status=400
            )

        person = attendance_code.person

        if Attendance.objects.filter(
            person=person,
            date=today
        ).exists():

            return Response({
                "message": "Attendance already recorded.",
                "employee": {
                    "name": person.name,
                    "email": person.email,
                    "department": person.department
                }
            })

        with transaction.atomic():

            Attendance.objects.create(
                person=person,
                date=today,
                status="Present",
                time_submitted=timezone.now()
            )

            attendance_code.used = True
            attendance_code.save(update_fields=["used"])

        return Response({

            "message": "Attendance recorded successfully.",

            "employee": {

                "name": person.name,
                "email": person.email,
                "department": person.department,

            },

            "time": timezone.now().strftime("%I:%M:%S %p")

        })


# ==========================================================
# TODAY ATTENDANCE
# ==========================================================

class TodayAttendanceView(generics.ListAPIView):

    serializer_class = AttendanceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        profile = get_facility_filter(self.request)

        queryset = Attendance.objects.filter(
            date=timezone.localdate()
        )

        if profile.role == "SUPER_ADMIN":
            return queryset

        return queryset.filter(
            person__facility=profile.facility
        )


# ==========================================================
# GENERATE DAILY CODES
# ==========================================================

class GenerateAttendanceCodesView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        today = timezone.localdate()

        profile = get_facility_filter(request)

        if profile.role == "SUPER_ADMIN":

            people = Person.objects.all()

        else:

            people = Person.objects.filter(
                facility=profile.facility
            )

        count = 0

        for person in people:

            code = generate_code()

            AttendanceCode.objects.update_or_create(

                person=person,

                date=today,

                defaults={

                    "code": code,

                    "used": False

                }

            )

            send_attendance_email(

                person.email,

                person.name,

                code

            )

            count += 1

        return Response({

            "message": "Attendance codes generated successfully.",

            "count": count

        })
        
        
# ==========================================================
# ATTENDANCE DASHBOARD
# ==========================================================

class AttendanceDashboardView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        today = timezone.localdate()

        profile = get_facility_filter(request)

        if profile.role == "SUPER_ADMIN":

            people = Person.objects.all()

            attendance = Attendance.objects.filter(
                date=today
            )

        else:

            people = Person.objects.filter(
                facility=profile.facility
            )

            attendance = Attendance.objects.filter(
                date=today,
                person__facility=profile.facility
            )

        total_workers = people.count()

        present = attendance.filter(
            status="Present"
        ).count()

        absent = attendance.filter(
            status="Absent"
        ).count()

        leave = attendance.filter(
            status="Leave"
        ).count()

        workshop = attendance.filter(
            status="Workshop"
        ).count()

        not_marked = max(
            total_workers - attendance.count(),
            0
        )

        attendance_rate = 0

        if total_workers > 0:

            attendance_rate = round(
                (present / total_workers) * 100,
                2
            )

        return Response({

            "date": today,

            "total_workers": total_workers,

            "present": present,

            "absent": absent,

            "leave": leave,

            "workshop": workshop,

            "not_marked_yet": not_marked,

            "attendance_rate": attendance_rate

        })


# ==========================================================
# WEEKLY ANALYTICS
# ==========================================================

class WeeklyAttendanceAnalyticsView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        profile = get_facility_filter(request)

        today = timezone.localdate()

        results = []

        for i in range(6, -1, -1):

            day = today - timedelta(days=i)

            attendance = Attendance.objects.filter(
                date=day
            )

            if profile.role != "SUPER_ADMIN":

                attendance = attendance.filter(
                    person__facility=profile.facility
                )

            present = attendance.filter(
                status="Present"
            ).count()

            absent = attendance.filter(
                status="Absent"
            ).count()

            leave = attendance.filter(
                status="Leave"
            ).count()

            workshop = attendance.filter(
                status="Workshop"
            ).count()

            results.append({

                "date": day,

                "present": present,

                "absent": absent,

                "leave": leave,

                "workshop": workshop

            })

        return Response(results)


# ==========================================================
# RECENT ATTENDANCE
# ==========================================================

class RecentAttendanceView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        profile = get_facility_filter(request)

        today = timezone.localdate()

        attendance = Attendance.objects.select_related(
            "person"
        ).filter(
            date=today
        )

        if profile.role != "SUPER_ADMIN":

            attendance = attendance.filter(
                person__facility=profile.facility
            )

        attendance = attendance.order_by(
            "-time_submitted"
        )[:10]

        data = []

        for record in attendance:

            data.append({

                "id": record.id,

                "employee": record.person.name,

                "department": record.person.department,

                "status": record.status,

                "time_in": record.time_submitted.strftime("%H:%M:%S")
                if record.time_submitted else "",

                "time_out": record.time_out.strftime("%H:%M:%S")
                if record.time_out else ""

            })

        return Response(data)
    

# ==========================================================
# MONTHLY EXCEL REPORT
# ==========================================================

class DownloadMonthlyReportView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        profile = get_facility_filter(request)

        today = timezone.localdate()

        year = today.year
        month = today.month

        total_days = monthrange(year, month)[1]

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = f"{today.strftime('%B')} Attendance"

        headers = ["Employee", "Department"]

        for day in range(1, total_days + 1):
            headers.append(str(day))

        headers.extend([
            "Present",
            "Absent",
            "Leave",
            "Workshop"
        ])

        sheet.append(headers)

        if profile.role == "SUPER_ADMIN":

            employees = Person.objects.all().order_by("name")

        else:

            employees = Person.objects.filter(
                facility=profile.facility
            ).order_by("name")

        for employee in employees:

            row = [
                employee.name,
                employee.department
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
                    date__day=day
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
                workshop
            ])

            sheet.append(row)

        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        response["Content-Disposition"] = (
            f'attachment; filename="Attendance_Report_{today.strftime("%B_%Y")}.xlsx"'
        )

        workbook.save(response)

        return response


# ==========================================================
# MANUAL ATTENDANCE UPDATE
# ==========================================================

class UpdateAttendanceStatusView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        profile = get_facility_filter(request)

        person_id = request.data.get("person_id")
        date = request.data.get("date")
        status_value = request.data.get("status")

        try:

            if profile.role == "SUPER_ADMIN":

                person = Person.objects.get(id=person_id)

            else:

                person = Person.objects.get(
                    id=person_id,
                    facility=profile.facility
                )

        except Person.DoesNotExist:

            return Response(
                {"error": "Employee not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        attendance, created = Attendance.objects.get_or_create(

            person=person,

            date=date,

            defaults={
                "status": status_value
            }

        )

        if not created:

            attendance.status = status_value
            attendance.save()

        return Response({

            "message": "Attendance updated successfully."

        })


# ==========================================================
# CLOCK OUT
# ==========================================================

class ClockOutView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        profile = get_facility_filter(request)

        attendance_id = request.data.get("attendance_id")

        try:

            if profile.role == "SUPER_ADMIN":

                attendance = Attendance.objects.get(
                    id=attendance_id
                )

            else:

                attendance = Attendance.objects.get(
                    id=attendance_id,
                    person__facility=profile.facility
                )

        except Attendance.DoesNotExist:

            return Response(
                {"error": "Attendance record not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        attendance.time_out = timezone.now()
        attendance.save(update_fields=["time_out"])

        return Response({

            "message": "Clock out successful.",

            "time_out": attendance.time_out.strftime("%H:%M:%S")

        })