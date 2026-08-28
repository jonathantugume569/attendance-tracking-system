from rest_framework import viewsets
from .models import Facility
from .serializers import FacilitySerializer
from users.permissions import IsSuperAdmin
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from users.models import UserProfile


class FacilityViewSet(viewsets.ModelViewSet):

    queryset = Facility.objects.all().order_by("name")

    serializer_class = FacilitySerializer

    permission_classes = [IsSuperAdmin]



class FacilityDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Facility.objects.all()
    serializer_class = FacilitySerializer
    permission_classes = [IsAuthenticated]

    def perform_destroy(self, instance):

        # Delete every facility admin assigned to this facility
        profiles = UserProfile.objects.filter(
            facility=instance,
            role="FACILITY_ADMIN"
        )

        for profile in profiles:
            profile.user.delete()

        # Delete the facility
        # Employees will be deleted automatically because
        # Person.facility uses CASCADE.
        instance.delete()