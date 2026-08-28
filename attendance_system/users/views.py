from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .models import Person
from .serializers import PersonSerializer
from django.contrib.auth import authenticate
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from .models import UserProfile
from django.contrib.auth.models import User
from facilities.models import Facility
from .serializers import UserSerializer
from django.shortcuts import get_object_or_404
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.urls import reverse



class PersonListCreateView(generics.ListCreateAPIView):
    serializer_class = PersonSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        profile = user.userprofile

        # Super Admin sees everyone
        if profile.role == "SUPER_ADMIN":
            return Person.objects.all()

        # Facility Admin sees only their employees
        return Person.objects.filter(
            facility=profile.facility
        )

    def perform_create(self, serializer):
        user = self.request.user
        profile = user.userprofile

        if profile.role == "SUPER_ADMIN":
            serializer.save()

        else:
            serializer.save(
                facility=profile.facility
            )


class PersonUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = PersonSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        profile = user.userprofile

        if profile.role == "SUPER_ADMIN":
            return Person.objects.all()

        return Person.objects.filter(
            facility=profile.facility
        )
        

class LoginView(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request):

        username = request.data.get("username")
        password = request.data.get("password")

        user = authenticate(
            username=username,
            password=password
        )

        if not user:
            return Response(
                {"error": "Invalid credentials"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        refresh = RefreshToken.for_user(user)

        profile = user.userprofile

        return Response({

            "access": str(refresh.access_token),

            "refresh": str(refresh),

            "role": profile.role,

            "facility": (
                {
                    "id": profile.facility.id,
                    "name": profile.facility.name,
                }
                if profile.facility
                else None
            )

        })
        

class CreateFacilityAdminView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        profile = request.user.userprofile

        if profile.role != "SUPER_ADMIN":
            return Response(
                {"error": "Permission denied"},
                status=status.HTTP_403_FORBIDDEN,
            )

        username = request.data.get("username")
        email = request.data.get("email")
        password = request.data.get("password")
        facility_id = request.data.get("facility")

        if not username or not password or not facility_id:
            return Response(
                {"error": "Username, password and facility are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if User.objects.filter(username=username).exists():
            return Response(
                {"error": "Username already exists."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            facility = Facility.objects.get(id=facility_id)

        except Facility.DoesNotExist:
            return Response(
                {"error": "Facility not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
        )

        UserProfile.objects.create(
            user=user,
            facility=facility,
            role="FACILITY_ADMIN",
        )

        return Response(
            {
                "message": "Facility administrator created successfully."
            },
            status=status.HTTP_201_CREATED,
        )
        
        
class FacilityAdminListView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        profile = request.user.userprofile

        if profile.role != "SUPER_ADMIN":
            return Response(
                {"error": "Permission denied"},
                status=status.HTTP_403_FORBIDDEN,
            )

        admins = UserProfile.objects.filter(
            role="FACILITY_ADMIN"
        ).select_related(
            "user",
            "facility",
        )

        data = []

        for admin in admins:

            data.append({

                "id": admin.id,

                "username": admin.user.username,

                "email": admin.user.email,

                "facility": admin.facility.id if admin.facility else None,

                "facility_name": admin.facility.name if admin.facility else "",

                "role": admin.role,

            })

        return Response(data)


class FacilityAdminUpdateView(generics.UpdateAPIView):

    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        profile = get_object_or_404(
            UserProfile,
            pk=self.kwargs["pk"],
            role="FACILITY_ADMIN"
        )

        return profile.user


class ForgotPasswordView(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request):

        email = request.data.get("email")

        try:
            user = User.objects.get(email=email)

        except User.DoesNotExist:
            return Response(
                {"error": "Email not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Check that the user is a Super Admin
        profile = user.userprofile

        if profile.role != "SUPER_ADMIN":
            return Response(
                {
                    "error": "Password reset is only available for Super Admins."
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        token = default_token_generator.make_token(user)

        reset_link = (
            f"http://localhost:3000/reset-password/"
            f"{user.pk}/{token}"
        )

        send_mail(
            "Password Reset",
            f"Click this link to reset your password:\n\n{reset_link}",
            None,
            [email],
        )

        return Response(
            {"message": "Password reset email sent."}
        )
        
        
class ResetPasswordView(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request, uid, token):

        password = request.data.get("password")

        try:
            user = User.objects.get(pk=uid)

        except User.DoesNotExist:
            return Response(
                {"error": "Invalid user"},
                status=400,
            )

        if not default_token_generator.check_token(user, token):

            return Response(
                {"error": "Invalid or expired token"},
                status=400,
            )

        user.set_password(password)

        user.save()

        return Response(
            {"message": "Password changed successfully"}
        )