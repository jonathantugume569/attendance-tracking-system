from django.urls import path, include

from rest_framework.routers import DefaultRouter

from .views import FacilityViewSet, FacilityDetailView


router = DefaultRouter()

router.register(
    "",
    FacilityViewSet,
    basename="facility"
)

urlpatterns = [

    path(
        "",
        include(router.urls)
    ),
    
    path(
        "facilities/<int:pk>/",
        FacilityDetailView.as_view(),
    ),

]