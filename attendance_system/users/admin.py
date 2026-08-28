from django.contrib import admin
from .models import Person


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    list_display = (
        "employee_id",
        "name",
        "facility",
        "department",
        "email",
    )

    search_fields = (
        "name",
        "employee_id",
        "email",
    )

    list_filter = (
        "facility",
        "department",
    )
