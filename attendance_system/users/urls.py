from django.urls import path

from .views import (
    PersonListCreateView,
    PersonUpdateDeleteView,
    LoginView,
    CreateFacilityAdminView,
    FacilityAdminListView,
    FacilityAdminUpdateView,
    ResetPasswordView,
    ForgotPasswordView
)

urlpatterns = [

    path(
        "people/",
        PersonListCreateView.as_view(),
        name="people",
    ),

    path(
        "people/<int:pk>/",
        PersonUpdateDeleteView.as_view(),
        name="person-detail",
    ),

    path(
        "login/",
        LoginView.as_view(),
        name="login",
    ),

    path(
        "create-admin/",
        CreateFacilityAdminView.as_view(),
        name="create-admin",
    ),

    path(
        "facility-admins/",
        FacilityAdminListView.as_view(),
        name="facility-admins",
    ),
    path(
        "facility-admins/<int:pk>/",
        FacilityAdminUpdateView.as_view(),
        name="facility-admin-update",
    ),
    path(
        "forgot-password/",
        ForgotPasswordView.as_view(),
    ),

    path(
        "reset-password/<int:uid>/<str:token>/",
        ResetPasswordView.as_view(),
    ),

]