from rest_framework.permissions import BasePermission


class IsSuperAdmin(BasePermission):

    def has_permission(self, request, view):

        return (
            request.user.is_authenticated and
            request.user.userprofile.role == "SUPER_ADMIN"
        )


class IsFacilityAdmin(BasePermission):

    def has_permission(self, request, view):

        return (
            request.user.is_authenticated and
            request.user.userprofile.role == "FACILITY_ADMIN"
        )


class IsAdmin(BasePermission):

    def has_permission(self, request, view):

        return (
            request.user.is_authenticated and
            request.user.userprofile.role in [
                "SUPER_ADMIN",
                "FACILITY_ADMIN",
            ]
        )