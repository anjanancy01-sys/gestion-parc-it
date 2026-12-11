from django.shortcuts import render

from apps.maintenance.models import MaintenanceTicket
from .models import Asset


def dashboard(request):
    assets = Asset.objects.select_related("category")
    open_tickets_count = MaintenanceTicket.objects.exclude(
        status=MaintenanceTicket.Status.RESOLVED
    ).count()

    context = {
        "total_assets": assets.count(),
        "available_assets": assets.filter(status=Asset.Status.AVAILABLE).count(),
        "assigned_assets": assets.filter(status=Asset.Status.ASSIGNED).count(),
        "maintenance_assets": assets.filter(status=Asset.Status.MAINTENANCE).count(),
        "open_tickets_count": open_tickets_count,
        "recent_assets": assets[:10],
    }
    return render(request, "dashboard.html", context)