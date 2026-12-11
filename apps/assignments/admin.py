from django.contrib import admin

from .models import Assignment


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ("asset", "employee", "assigned_date", "returned_date", "is_active")
    list_filter = ("is_active", "assigned_date")
    search_fields = ("asset__asset_tag", "asset__name", "employee__username")