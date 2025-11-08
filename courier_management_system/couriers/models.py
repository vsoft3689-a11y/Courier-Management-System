from django.db import models
from django.conf import settings
from django.utils.crypto import get_random_string


class Courier(models.Model):
    STATUS_PENDING = 'PENDING'
    STATUS_IN_TRANSIT = 'IN_TRANSIT'
    STATUS_DELIVERED = 'DELIVERED'
    STATUS_CANCELLED = 'CANCELLED'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_IN_TRANSIT, 'In Transit'),
        (STATUS_DELIVERED, 'Delivered'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    tracking_id = models.CharField(max_length=20, unique=True, editable=False)
    product_name = models.CharField(max_length=255)
    product_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    product_weight = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    sender_name = models.CharField(max_length=255)

    receiver_name = models.CharField(max_length=255)
    receiver_email = models.EmailField()
    receiver_phone = models.CharField(max_length=20)

    origin = models.CharField(max_length=255)
    destination = models.CharField(max_length=255)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    expected_delivery_date = models.DateField(null=True, blank=True)
    remarks = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)

    def save(self, *args, **kwargs):
        if not self.tracking_id:
            # Generate short unique ID like TRK-XXXXXX
            self.tracking_id = f"TRK{get_random_string(8).upper()}"
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.tracking_id} - {self.product_name} ({self.get_status_display()})"


class CourierStatusHistory(models.Model):
    courier = models.ForeignKey(Courier, on_delete=models.CASCADE, related_name='history')
    status = models.CharField(max_length=20, choices=Courier.STATUS_CHOICES)
    timestamp = models.DateTimeField()
    remarks = models.TextField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.courier.tracking_id} @ {self.timestamp:%Y-%m-%d %H:%M} - {self.status}"
