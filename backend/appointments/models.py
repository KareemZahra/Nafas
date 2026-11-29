from django.conf import settings
from django.db import models
from django.db.models import F, Q

ACTIVE_BOOKING_STATUSES = [
    "pending_payment",
    "confirmed",
    "in_progress",
    "reschedule_pending",
]


class AvailabilityRule(models.Model):
    DAY_CHOICES = [
        (0, "Monday"),
        (1, "Tuesday"),
        (2, "Wednesday"),
        (3, "Thursday"),
        (4, "Friday"),
        (5, "Saturday"),
        (6, "Sunday"),
    ]

    pro = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="availability_rules"
    )
    day_of_week = models.PositiveSmallIntegerField(choices=DAY_CHOICES)
    start_time = models.TimeField()
    end_time = models.TimeField()
    session_minutes = models.PositiveSmallIntegerField(default=45)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(end_time__gt=F("start_time")),
                name="availability_end_after_start",
            ),
        ]

    def __str__(self):
        return f"{self.pro.email} - day {self.day_of_week} {self.start_time}-{self.end_time}"


class Booking(models.Model):
    TYPE_CHOICES = [
        ("scheduled", "Scheduled"),
        ("instant", "Instant"),
    ]
    CHANNEL_CHOICES = [
        ("video", "Video"),
        ("audio", "Audio"),
        ("chat", "Chat"),
    ]
    CURRENCY_CHOICES = [
        ("SYP", "SYP"),
        ("USD", "USD"),
    ]
    STATUS_CHOICES = [
        ("pending_payment", "Pending payment"),
        ("confirmed", "Confirmed"),
        ("in_progress", "In progress"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
        ("client_noshow", "Client no-show"),
        ("pro_noshow", "Professional no-show"),
        ("reschedule_pending", "Reschedule pending"),
    ]

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="client_bookings"
    )
    pro = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="pro_bookings"
    )
    session_type = models.CharField(max_length=10, choices=TYPE_CHOICES, default="scheduled")
    channel = models.CharField(max_length=10, choices=CHANNEL_CHOICES)
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending_payment")
    price_amount = models.PositiveIntegerField(default=0)
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, default="SYP")
    room_name = models.CharField(max_length=64, unique=True, null=True, blank=True)
    is_compensatory = models.BooleanField(default=False)
    lock_expires_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancel_reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-start_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["pro", "start_at"],
                condition=Q(status__in=ACTIVE_BOOKING_STATUSES),
                name="unique_active_booking_per_pro_slot",
            ),
            models.CheckConstraint(
                condition=Q(end_at__gt=F("start_at")),
                name="booking_end_after_start",
            ),
        ]

    def __str__(self):
        return f"Booking {self.pk}: {self.client.email} with {self.pro.email} at {self.start_at}"