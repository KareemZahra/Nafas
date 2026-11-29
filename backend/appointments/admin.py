from django.contrib import admin

from .models import AvailabilityRule, Booking


@admin.register(AvailabilityRule)
class AvailabilityRuleAdmin(admin.ModelAdmin):
    list_display = ("pro", "day_of_week", "start_time", "end_time", "session_minutes", "is_active")
    list_filter = ("day_of_week", "is_active")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("id", "client", "pro", "start_at", "status", "session_type", "channel")
    list_filter = ("status", "session_type", "channel")
    search_fields = ("client__email", "pro__email")