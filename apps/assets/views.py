import csv

from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.assignments.models import Assignment
from apps.maintenance.models import MaintenanceTicket
from .forms import AssetForm, AssignmentForm, MaintenanceTicketForm
from .models import Asset, Category


def _filter_assets(request):
    query = request.GET.get("q", "").strip()
    status_filter = request.GET.get("status", "").strip()
    category_filter = request.GET.get("category", "").strip()

    all_assets = Asset.objects.select_related("category")
    filtered_assets = all_assets

    if query:
        filtered_assets = filtered_assets.filter(
            Q(asset_tag__icontains=query)
            | Q(name__icontains=query)
            | Q(brand__icontains=query)
            | Q(serial_number__icontains=query)
            | Q(location__icontains=query)
            | Q(wifi_ssid__icontains=query)
        )
    if status_filter:
        filtered_assets = filtered_assets.filter(status=status_filter)
    if category_filter:
        filtered_assets = filtered_assets.filter(category_id=category_filter)

    return all_assets, filtered_assets, query, status_filter, category_filter


@login_required
def dashboard(request):
    all_assets, filtered_assets, query, status_filter, category_filter = _filter_assets(request)

    wifi_assets = all_assets.filter(
        Q(category__name__icontains="wi-fi")
        | Q(category__name__icontains="wifi")
        | ~Q(wifi_ssid="")
    ).distinct()
    active_wifi_count = wifi_assets.filter(
        status__in=[Asset.Status.AVAILABLE, Asset.Status.ASSIGNED]
    ).count()

    active_assignments = Assignment.objects.select_related(
        "asset", "employee", "employee__user"
    ).filter(is_active=True)[:10]
    open_tickets = MaintenanceTicket.objects.select_related("asset", "assigned_to").exclude(
        status=MaintenanceTicket.Status.RESOLVED
    )[:10]

    context = {
        "total_assets": all_assets.count(),
        "available_assets": all_assets.filter(status=Asset.Status.AVAILABLE).count(),
        "assigned_assets": all_assets.filter(status=Asset.Status.ASSIGNED).count(),
        "maintenance_assets": all_assets.filter(status=Asset.Status.MAINTENANCE).count(),
        "open_tickets_count": MaintenanceTicket.objects.exclude(
            status=MaintenanceTicket.Status.RESOLVED
        ).count(),
        "wifi_assets": wifi_assets,
        "wifi_total_count": wifi_assets.count(),
        "active_wifi_count": active_wifi_count,
        "assets": filtered_assets,
        "categories": Category.objects.all(),
        "status_choices": Asset.Status.choices,
        "active_assignments": active_assignments,
        "open_tickets": open_tickets,
        "query": query,
        "status_filter": status_filter,
        "category_filter": category_filter,
    }
    return render(request, "dashboard.html", context)


@login_required
def asset_detail(request, pk):
    asset = get_object_or_404(Asset.objects.select_related("category"), pk=pk)
    assignments = Assignment.objects.select_related("employee", "employee__user").filter(
        asset=asset
    ).order_by("-assigned_date", "-id")
    tickets = MaintenanceTicket.objects.select_related("assigned_to").filter(
        asset=asset
    ).order_by("-created_at", "-id")
    return render(
        request,
        "parc/asset_detail.html",
        {
            "asset": asset,
            "assignments": assignments,
            "tickets": tickets,
        },
    )


@login_required
def export_assets_csv(request):
    _, filtered_assets, _, _, _ = _filter_assets(request)

    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="inventaire_parc_it.csv"'
    response.write("\ufeff")

    writer = csv.writer(response, delimiter=";")
    writer.writerow(["Tag", "Nom", "Marque", "Modèle", "Catégorie", "Emplacement", "SSID Wi-Fi", "Adresse IP", "Statut", "N° Série"])
    for asset in filtered_assets:
        writer.writerow([
            asset.asset_tag,
            asset.name,
            asset.brand,
            asset.model_name,
            asset.category.name,
            asset.location,
            asset.wifi_ssid,
            asset.ip_address or "",
            asset.get_status_display(),
            asset.serial_number,
        ])
    return response


@login_required
@require_POST
def assignment_close(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk)
    assignment.is_active = False
    if not assignment.returned_date:
        assignment.returned_date = timezone.localdate()
    assignment.save()
    return redirect("dashboard")


@login_required
@require_POST
def ticket_resolve(request, pk):
    ticket = get_object_or_404(MaintenanceTicket, pk=pk)
    ticket.status = MaintenanceTicket.Status.RESOLVED
    if not ticket.resolved_at:
        ticket.resolved_at = timezone.now()
    ticket.save()
    return redirect("dashboard")


@login_required
def asset_create(request):
    if request.method == "POST":
        form = AssetForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("dashboard")
    else:
        form = AssetForm()
    return render(
        request,
        "parc/form_page.html",
        {
            "page_title": "Nouvel équipement",
            "submit_label": "Enregistrer l'équipement",
            "form": form,
        },
    )


@login_required
def asset_update(request, pk):
    asset = get_object_or_404(Asset, pk=pk)
    if request.method == "POST":
        form = AssetForm(request.POST, instance=asset)
        if form.is_valid():
            form.save()
            return redirect("dashboard")
    else:
        form = AssetForm(instance=asset)
    return render(
        request,
        "parc/form_page.html",
        {
            "page_title": f"Modifier l'équipement ({asset.asset_tag})",
            "submit_label": "Mettre à jour l'équipement",
            "form": form,
        },
    )


@login_required
def asset_delete(request, pk):
    asset = get_object_or_404(Asset, pk=pk)
    error_message = None
    if request.method == "POST":
        try:
            asset.delete()
            return redirect("dashboard")
        except IntegrityError:
            error_message = (
                "Impossible de supprimer cet équipement car il est lié à des affectations "
                "ou des tickets de maintenance. Passez plutôt son statut à « Hors service »."
            )
    return render(
        request,
        "parc/asset_confirm_delete.html",
        {
            "asset": asset,
            "error_message": error_message,
        },
    )


@login_required
def assignment_create(request):
    if request.method == "POST":
        form = AssignmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("dashboard")
    else:
        form = AssignmentForm()
    return render(
        request,
        "parc/form_page.html",
        {
            "page_title": "Nouvelle affectation",
            "submit_label": "Enregistrer l'affectation",
            "form": form,
        },
    )


@login_required
def ticket_create(request):
    if request.method == "POST":
        form = MaintenanceTicketForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.reported_by = request.user
            ticket.save()
            return redirect("dashboard")
    else:
        form = MaintenanceTicketForm()
    return render(
        request,
        "parc/form_page.html",
        {
            "page_title": "Nouveau ticket de maintenance",
            "submit_label": "Enregistrer le ticket",
            "form": form,
        },
    )
