from django.urls import path

from .views import (
    VerifyAttendanceCodeView,
    TodayAttendanceView, 
    AttendanceDashboardView,
    WeeklyAttendanceAnalyticsView,
    DownloadMonthlyReportView,
    UpdateAttendanceStatusView,
    RecentAttendanceView,
    ClockOutView,
)


urlpatterns = [
    path(
        'dashboard/', 
        AttendanceDashboardView.as_view(), 
        name='attendance-dashboard'
        ),
    path(
        'verify-code/',
        VerifyAttendanceCodeView.as_view(),
        name='verify-code'
    ),

    path(
        'today/',
        TodayAttendanceView.as_view(),
        name='today-attendance'
    ),
    path(
        'analytics/',
        WeeklyAttendanceAnalyticsView.as_view(),
        name='analytics'
    ),
    path(
        "download-report/",
        DownloadMonthlyReportView.as_view(),
        name="download-report"
    ),
    path(
        "update-status/",
        UpdateAttendanceStatusView.as_view(),
        name="update-status",
    ),
    # Recent attendance (replaces Monthly Summary)
    path(
        "recent/",
        RecentAttendanceView.as_view(),
        name="recent-attendance",
    ),

    # Clock Out
    path(
        "clock-out/",
        ClockOutView.as_view(),
        name="clock-out",
    ),
]