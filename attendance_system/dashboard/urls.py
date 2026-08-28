from django.urls import path
from .views import SuperAdminDashboardView

urlpatterns = [

    path(
        "",
        SuperAdminDashboardView.as_view(),
        name="dashboard",
    ),

]