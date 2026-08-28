from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):

    @classmethod
    def get_token(cls, user):
        return super().get_token(user)

    def validate(self, attrs):

        data = super().validate(attrs)

        profile = self.user.userprofile

        data["role"] = profile.role

        if profile.facility:

            data["facility"] = {
                "id": profile.facility.id,
                "name": profile.facility.name,
            }

        else:

            data["facility"] = None

        return data