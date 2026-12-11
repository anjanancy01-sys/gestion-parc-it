from django.contrib import admin

from .models import MaintenanceTicket


@admin.register(MaintenanceTicket)
class MaintenanceTicketAdmin(admin.ModelAdmin):
    list_display = ("title", "asset", "priority", "status", "assigned_to", "created_at")
    list_filter = ("priority", "status", "created_at")
    search_fields = ("title", "description", "asset__asset_tag", "asset__name")
