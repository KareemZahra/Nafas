from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import ClientRegisterView, LoginView, MeView, ResendOTPView, VerifyEmailView

urlpatterns = [
    path("register/client/", ClientRegisterView.as_view()),
    path("verify-email/", VerifyEmailView.as_view()),
    path("resend-otp/", ResendOTPView.as_view()),
    path("login/", LoginView.as_view()),
    path("token/refresh/", TokenRefreshView.as_view()),
    path("me/", MeView.as_view()),
]