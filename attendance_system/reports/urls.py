from django.urls import path

from .views import SuperAdminDownloadReportView

urlpatterns = [

    path(
        "download/",
        SuperAdminDownloadReportView.as_view(),
        name="superadmin-download-report",
    ),

]