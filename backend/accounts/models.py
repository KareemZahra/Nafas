from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", "admin")
        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    ROLE_CHOICES = [
        ("client", "Client"),
        ("specialist", "Specialist"),
        ("counselor", "Counselor"),
        ("admin", "Admin"),
    ]
    GENDER_CHOICES = [
        ("M", "Male"),
        ("F", "Female"),
    ]

    username = None
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, unique=True, null=True, blank=True)
    full_name = models.CharField(max_length=150)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="client")
    is_email_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name", "gender"]

    objects = UserManager()

    def __str__(self):
        return self.email
class ClientProfile(models.Model):
    PRO_GENDER_CHOICES = [
        ("all", "All"),
        ("male", "Male"),
        ("female", "Female"),
    ]
    CHANNEL_CHOICES = [
        ("video", "Video"),
        ("audio", "Audio"),
        ("chat", "Chat"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="client_profile")
    governorate = models.CharField(max_length=50, blank=True)
    age = models.PositiveSmallIntegerField(null=True, blank=True)
    marital_status = models.CharField(max_length=30, blank=True)
    preferred_pro_gender = models.CharField(max_length=10, choices=PRO_GENDER_CHOICES, default="all")
    preferred_channel = models.CharField(max_length=10, choices=CHANNEL_CHOICES, default="video")

    def __str__(self):
        return f"Client: {self.user.email}"


class ProfessionalProfile(models.Model):
    TYPE_CHOICES = [
        ("specialist", "Specialist"),
        ("counselor", "Counselor"),
    ]
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="professional_profile")
    pro_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    specialty = models.CharField(max_length=100, blank=True)
    sub_specialty = models.CharField(max_length=100, blank=True)
    license_number = models.CharField(max_length=50, blank=True)
    certificate_file = models.FileField(upload_to="certificates/", blank=True)
    cv_file = models.FileField(upload_to="cvs/", blank=True)
    bio = models.TextField(blank=True)
    experience_years = models.PositiveSmallIntegerField(default=0)
    supported_channels = models.JSONField(default=list, blank=True)
    price_syp = models.PositiveIntegerField(default=0)
    price_usd = models.PositiveIntegerField(default=0)
    is_instant_available = models.BooleanField(default=False)
    approval_status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    rejection_reason = models.TextField(blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.pro_type}: {self.user.email}"
class OTPCode(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="otp_codes")
    code_hash = models.CharField(max_length=128)
    expires_at = models.DateTimeField()
    attempts = models.PositiveSmallIntegerField(default=0)
    used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"OTP for {self.user.email}"


class ConsentRecord(models.Model):
    CONSENT_CHOICES = [
        ("terms", "Terms"),
        ("privacy", "Privacy"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="consents")
    consent_type = models.CharField(max_length=20, choices=CONSENT_CHOICES)
    version = models.CharField(max_length=20)
    accepted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} - {self.consent_type} v{self.version}"    