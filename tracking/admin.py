from django.contrib import admin
from .models import Tracking, TrackingEvent


class TrackingEventInline(admin.TabularInline):
    model = TrackingEvent
    extra = 0
    readonly_fields = ("created_at",)


@admin.register(Tracking)
class TrackingAdmin(admin.ModelAdmin):
    list_display = ("tracking_id", "status", "current_location", "updated_at")
    search_fields = ("tracking_id", "current_location", "origin", "destination", "recipient_name")
    list_filter = ("status",)
    inlines = (TrackingEventInline,)


@admin.register(TrackingEvent)
class TrackingEventAdmin(admin.ModelAdmin):
    list_display = ("tracking", "status", "timestamp", "location", "created_by", "created_at")
    search_fields = ("tracking__tracking_id", "description", "location")
    list_filter = ("status",)
