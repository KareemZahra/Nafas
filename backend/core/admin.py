from django.contrib import admin

from .models import EmergencyContact


@admin.register(EmergencyContact)
class EmergencyContactAdmin(admin.ModelAdmin):
    list_display = ("governorate", "name", "phone", "kind", "is_active", "verified_at")
    list_filter = ("governorate", "kind", "is_active")
    search_fields = ("name", "phone")