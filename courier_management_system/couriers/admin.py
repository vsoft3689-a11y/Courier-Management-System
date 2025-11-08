from django.contrib import admin
from .models import Courier, CourierStatusHistory


class CourierStatusHistoryInline(admin.TabularInline):
    model = CourierStatusHistory
    extra = 0
    readonly_fields = ("timestamp", "created_by")


@admin.register(Courier)
class CourierAdmin(admin.ModelAdmin):
    list_display = ("tracking_id", "product_name", "status", "origin", "destination", "updated_at")
    search_fields = ("tracking_id", "product_name", "receiver_email", "receiver_phone", "origin", "destination")
    list_filter = ("status",)
    inlines = (CourierStatusHistoryInline,)


@admin.register(CourierStatusHistory)
class CourierStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ("courier", "status", "timestamp", "remarks", "created_by")
    list_filter = ("status",)
    search_fields = ("courier__tracking_id", "remarks", "courier__receiver_email", "courier__receiver_phone")
