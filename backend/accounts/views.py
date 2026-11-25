from rest_framework import generics
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


from .models import User
from .otp import OTPError, send_otp, verify_otp
from .serializers import (
    ClientRegisterSerializer,
    EmailSerializer,
    LoginSerializer,
    UserSerializer,
    VerifyEmailSerializer,
)
from rest_framework_simplejwt.views import TokenObtainPairView

class ClientRegisterView(generics.CreateAPIView):
    serializer_class = ClientRegisterSerializer
    permission_classes = [AllowAny]

    def perform_create(self, serializer):
        user = serializer.save()
        send_otp(user)


class VerifyEmailView(generics.GenericAPIView):
    serializer_class = VerifyEmailSerializer
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        code = serializer.validated_data["code"]

        user = User.objects.filter(email__iexact=email).first()
        if user is None:
            return Response({"detail": "Invalid code."}, status=400)
        try:
            verify_otp(user, code)
        except OTPError as error:
            return Response({"detail": str(error)}, status=400)
        return Response({"detail": "Email verified."})


class ResendOTPView(generics.GenericAPIView):
    serializer_class = EmailSerializer
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]

        user = User.objects.filter(email__iexact=email, is_email_verified=False).first()
        if user is not None:
            try:
                send_otp(user)
            except OTPError as error:
                return Response({"detail": str(error)}, status=429)
        return Response({"detail": "If the account exists, a new code was sent."})
class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer

class MeView(generics.RetrieveAPIView):
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user