from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import ClientProfile, ConsentRecord, OTPCode, ProfessionalProfile, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    ordering = ("email",)
    list_display = ("email", "full_name", "role", "is_email_verified", "is_active")
    list_filter = ("role", "is_active", "is_email_verified")
    search_fields = ("email", "full_name", "phone")

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal info", {"fields": ("full_name", "phone", "gender")}),
        ("Role", {"fields": ("role", "is_email_verified")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "full_name", "gender", "role", "password1", "password2"),
        }),
    )


@admin.register(ProfessionalProfile)
class ProfessionalProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "pro_type", "approval_status", "reviewed_at")
    list_filter = ("pro_type", "approval_status")
    search_fields = ("user__email", "user__full_name")


admin.site.register(ClientProfile)
admin.site.register(OTPCode)
admin.site.register(ConsentRecord)