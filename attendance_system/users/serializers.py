from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Person, UserProfile


class PersonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Person
        fields = "__all__"


class UserSerializer(serializers.ModelSerializer):

    facility = serializers.PrimaryKeyRelatedField(
        source="userprofile.facility",
        queryset=UserProfile._meta.get_field(
            "facility"
        ).remote_field.model.objects.all()
    )

    role = serializers.CharField(
        source="userprofile.role",
        read_only=True
    )

    password = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=True,
        style={"input_type": "password"},
    )

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "password",
            "facility",
            "role",
        ]

    def update(self, instance, validated_data):

        profile_data = validated_data.pop("userprofile", {})

        password = validated_data.pop("password", None)

        instance.username = validated_data.get(
            "username",
            instance.username,
        )

        instance.email = validated_data.get(
            "email",
            instance.email,
        )

        if password:
            instance.set_password(password)

        instance.save()

        profile = instance.userprofile

        profile.facility = profile_data.get(
            "facility",
            profile.facility,
        )

        profile.save()

        return instance