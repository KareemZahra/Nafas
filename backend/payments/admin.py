from django.contrib import admin

from .models import Payment, SessionCredit


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("id", "booking", "client", "amount", "currency", "method", "status", "created_at")
    list_filter = ("status", "method", "currency")
    search_fields = ("transaction_ref", "client__email")


@admin.register(SessionCredit)
class SessionCreditAdmin(admin.ModelAdmin):
    list_display = ("id", "client", "amount", "currency", "source_booking", "used_in_booking")
    search_fields = ("client__email",)