from django.db import models
from users.models import Person
from django.utils import timezone

STATUS_CHOICES = [
        ("Present", "Present"),
        ("Absent", "Absent"),
        ("Leave", "Leave"),
        ("Workshop", "Official Workshop"),
    ]


class AttendanceCode(models.Model):

    person = models.ForeignKey(
        Person,
        on_delete=models.CASCADE
    )

    code = models.CharField(
        max_length=6
    )

    date = models.DateField()

    used = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        default=timezone.now
    )

    class Meta:

        unique_together = [
            'person',
            'date'
        ]

    def __str__(self):

        return f"{self.person.name} - {self.date}"


class Attendance(models.Model):

    person = models.ForeignKey(

        Person,

        on_delete=models.CASCADE

    )

    date = models.DateField()

    time_submitted = models.DateTimeField(

        null=True,

        blank=True

    )
    
    time_out = models.DateTimeField(
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Absent"
    )

    class Meta:

        unique_together = [

            'person',

            'date'

        ]

    def __str__(self):

        return f"{self.person.name} - {self.date}"