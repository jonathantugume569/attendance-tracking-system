from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from facilities.models import Facility
from users.models import Person, UserProfile
from attendance.models import Attendance

from django.utils import timezone


class SuperAdminDashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        profile = request.user.userprofile

        if profile.role != "SUPER_ADMIN":
            return Response(
                {"error": "Permission denied"},
                status=403
            )

        today = timezone.localdate()

        total_facilities = Facility.objects.count()

        facility_admins = UserProfile.objects.filter(
            role="FACILITY_ADMIN"
        ).count()

        total_employees = Person.objects.count()

        present_today = Attendance.objects.filter(
            date=today,
            status="Present"
        ).count()

        absent_today = Attendance.objects.filter(
            date=today,
            status="Absent"
        ).count()

        attendance_rate = 0

        if total_employees > 0:
            attendance_rate = round(
                (present_today / total_employees) * 100,
                1
            )

        return Response({
            "total_facilities": total_facilities,
            "facility_admins": facility_admins,
            "total_employees": total_employees,
            "present_today": present_today,
            "absent_today": absent_today,
            "attendance_rate": attendance_rate,
        })