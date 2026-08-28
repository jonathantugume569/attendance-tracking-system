from django.db import models
from django.contrib.auth.models import User
from facilities.models import Facility



class Person(models.Model):

    facility = models.ForeignKey(
        Facility,
        on_delete=models.CASCADE,
        related_name="employees",
        null=True,      # Temporary
        blank=True      # Temporary
    )

    employee_id = models.CharField(
        max_length=50,
        null=True,
        blank=True
    )

    name = models.CharField(max_length=100)

    email = models.EmailField(unique=True)

    department = models.CharField(
        max_length=100,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class UserProfile(models.Model):

    ROLE_CHOICES = (
        ("SUPER_ADMIN", "Super Admin"),
        ("FACILITY_ADMIN", "Facility Admin"),
    )

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    facility = models.ForeignKey(
        Facility,
        null=True,
        blank=True,
        on_delete=models.SET_NULL
    )

    role = models.CharField(
        max_length=30,
        choices=ROLE_CHOICES,
        default="FACILITY_ADMIN"
    )

    def __str__(self):
        return self.user.username