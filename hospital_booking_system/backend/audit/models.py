from django.db import models
from django.conf import settings


class AuditLog(models.Model):
    ACTION_CHOICES = [
        ("BOOK_APPOINTMENT", "Book Appointment"),
        ("CANCEL_APPOINTMENT", "Cancel Appointment"),
        ("RESCHEDULE_APPOINTMENT", "Reschedule Appointment"),
        ("LOGIN", "Login"),
        ("LOGOUT", "Logout"),
    ]

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    action = models.CharField(max_length=50, choices=ACTION_CHOICES)

    entity_type = models.CharField(max_length=100)
    entity_id = models.PositiveIntegerField(null=True, blank=True)

    metadata = models.JSONField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.action} by {self.actor} at {self.created_at}"
