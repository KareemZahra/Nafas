from django.db import models
from django.db.models import Q


class EmergencyContact(models.Model):
    KIND_CHOICES = [
        ("ambulance", "Ambulance"),
        ("red_crescent", "Red Crescent"),
        ("mental_health_line", "Mental health line"),
        ("other", "Other"),
    ]

    governorate = models.CharField(max_length=50)
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=30)
    kind = models.CharField(max_length=30, choices=KIND_CHOICES)
    is_active = models.BooleanField(default=False)
    verified_at = models.DateTimeField(null=True, blank=True)
    source_note = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["governorate", "kind"]
        constraints = [
            models.CheckConstraint(
                condition=Q(is_active=False) | Q(verified_at__isnull=False),
                name="active_contact_must_be_verified",
                violation_error_message="An active contact must have a verification date.",
            ),
            models.UniqueConstraint(
                fields=["governorate", "phone"], name="unique_contact_per_governorate"
            ),
        ]

    def __str__(self):
        return f"{self.governorate} - {self.name}: {self.phone}"