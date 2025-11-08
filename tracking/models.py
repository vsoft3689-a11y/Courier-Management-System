from django.db import models
from django.contrib.auth import get_user_model


User = get_user_model()


class Tracking(models.Model):
    STATUS_PENDING = "PENDING"
    STATUS_PICKED_UP = "PICKED_UP"
    STATUS_IN_TRANSIT = "IN_TRANSIT"
    STATUS_OUT_FOR_DELIVERY = "OUT_FOR_DELIVERY"
    STATUS_DELIVERED = "DELIVERED"
    STATUS_RETURNED = "RETURNED"
    STATUS_FAILED_ATTEMPT = "FAILED_ATTEMPT"
    STATUS_CANCELLED = "CANCELLED"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_PICKED_UP, "Picked up"),
        (STATUS_IN_TRANSIT, "In transit"),
        (STATUS_OUT_FOR_DELIVERY, "Out for delivery"),
        (STATUS_DELIVERED, "Delivered"),
        (STATUS_RETURNED, "Returned"),
        (STATUS_FAILED_ATTEMPT, "Failed attempt"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    tracking_id = models.CharField(max_length=64, unique=True)
    status = models.CharField(max_length=32, choices=STATUS_CHOICES, default=STATUS_PENDING)
    origin = models.CharField(max_length=255, blank=True)
    destination = models.CharField(max_length=255, blank=True)
    current_location = models.CharField(max_length=255, blank=True)
    recipient_name = models.CharField(max_length=255, blank=True)
    expected_delivery_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def latest_event(self):
        return self.trackingevent_set.order_by('-timestamp').first()

    def __str__(self):
        return f"{self.tracking_id} — {self.get_status_display()}"


class TrackingEvent(models.Model):
    tracking = models.ForeignKey(Tracking, on_delete=models.CASCADE)
    status = models.CharField(max_length=32, choices=Tracking.STATUS_CHOICES)
    description = models.TextField(blank=True)
    location = models.CharField(max_length=255, blank=True)
    timestamp = models.DateTimeField()
    created_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.tracking.tracking_id} @ {self.timestamp:%Y-%m-%d %H:%M} — {self.status}"
