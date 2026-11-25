from django.contrib.auth import password_validation
from django.db import transaction
from rest_framework import serializers

from .models import ClientProfile, ConsentRecord, User
from rest_framework.exceptions import PermissionDenied
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class ClientRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    accept_terms = serializers.BooleanField(write_only=True)

    class Meta:
        model = User
        fields = ["email", "phone", "full_name", "gender", "password", "accept_terms"]
        extra_kwargs = {
            "phone": {"required": True, "allow_null": False, "allow_blank": False},
        }

    def validate_password(self, value):
        password_validation.validate_password(value)
        return value

    def validate_accept_terms(self, value):
        if not value:
            raise serializers.ValidationError("You must accept the terms and privacy policy.")
        return value

    @transaction.atomic
    def create(self, validated_data):
        validated_data.pop("accept_terms")
        password = validated_data.pop("password")
        user = User.objects.create_user(password=password, role="client", **validated_data)
        ClientProfile.objects.create(user=user)
        ConsentRecord.objects.create(user=user, consent_type="terms", version="1.0")
        ConsentRecord.objects.create(user=user, consent_type="privacy", version="1.0")
        return user
class EmailSerializer(serializers.Serializer):
    email = serializers.EmailField()


class VerifyEmailSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(min_length=6, max_length=6)
class LoginSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["role"] = user.role
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        if not self.user.is_email_verified:
            raise PermissionDenied("Email is not verified.")
        data["role"] = self.user.role
        data["full_name"] = self.user.full_name
        return data


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "full_name", "phone", "gender", "role", "is_email_verified"]
        read_only_fields = fields