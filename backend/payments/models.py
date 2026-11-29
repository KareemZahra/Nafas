from django.conf import settings
from django.db import models
from django.db.models import Q

from appointments.models import Booking


class Payment(models.Model):
    METHOD_CHOICES = [
        ("sham_cash_qr", "Sham Cash QR"),
        ("demo", "Demo"),
        ("credit", "Session credit"),
    ]
    STATUS_CHOICES = [
        ("awaiting_confirmation", "Awaiting confirmation"),
        ("paid", "Paid"),
        ("rejected", "Rejected"),
        ("refunded", "Refunded"),
    ]

    booking = models.ForeignKey(Booking, on_delete=models.PROTECT, related_name="payments")
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="payments"
    )
    amount = models.PositiveIntegerField()
    currency = models.CharField(max_length=3, choices=Booking.CURRENCY_CHOICES, default="SYP")
    method = models.CharField(max_length=20, choices=METHOD_CHOICES)
    transaction_ref = models.CharField(max_length=100, blank=True)
    proof_image = models.FileField(upload_to="payment_proofs/", blank=True)
    status = models.CharField(
        max_length=25, choices=STATUS_CHOICES, default="awaiting_confirmation"
    )
    confirmed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="confirmed_payments",
    )
    confirmed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["booking"],
                condition=Q(status="paid"),
                name="one_paid_payment_per_booking",
            ),
            models.UniqueConstraint(
                fields=["transaction_ref"],
                condition=~Q(transaction_ref="") & ~Q(status="rejected"),
                name="unique_transaction_ref",
            ),
        ]

    def __str__(self):
        return f"Payment {self.pk} for booking {self.booking_id}: {self.status}"


class SessionCredit(models.Model):
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="session_credits"
    )
    amount = models.PositiveIntegerField()
    currency = models.CharField(max_length=3, choices=Booking.CURRENCY_CHOICES, default="SYP")
    source_booking = models.ForeignKey(
        Booking, on_delete=models.PROTECT, related_name="credits_created"
    )
    used_in_booking = models.ForeignKey(
        Booking,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="credits_used",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["source_booking"], name="one_credit_per_source_booking"
            ),
        ]

    def __str__(self):
        return f"Credit {self.amount} {self.currency} for {self.client.email}"