from django import forms

from apps.assets.models import Asset
from apps.assignments.models import Assignment
from apps.maintenance.models import MaintenanceTicket


class AssetForm(forms.ModelForm):
    class Meta:
        model = Asset
        fields = [
            "asset_tag",
            "name",
            "brand",
            "model_name",
            "serial_number",
            "category",
            "status",
            "location",
            "ip_address",
            "wifi_ssid",
            "purchase_date",
            "warranty_end",
            "notes",
        ]
        labels = {
            "asset_tag": "Tag de l'équipement",
            "name": "Nom",
            "brand": "Marque",
            "model_name": "Modèle",
            "serial_number": "Numéro de série",
            "category": "Catégorie",
            "status": "Statut",
            "location": "Emplacement / Salle",
            "ip_address": "Adresse IP (optionnel)",
            "wifi_ssid": "SSID Wi-Fi (si borne Wi-Fi)",
            "purchase_date": "Date d'achat",
            "warranty_end": "Fin de garantie",
            "notes": "Notes",
        }
        widgets = {
            "purchase_date": forms.DateInput(attrs={"type": "date"}),
            "warranty_end": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }


class AssignmentForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = [
            "asset",
            "employee",
            "assigned_date",
            "returned_date",
            "is_active",
            "notes",
        ]
        labels = {
            "asset": "Équipement",
            "employee": "Employé",
            "assigned_date": "Date d'affectation",
            "returned_date": "Date de retour",
            "is_active": "Affectation active",
            "notes": "Notes",
        }
        widgets = {
            "assigned_date": forms.DateInput(attrs={"type": "date"}),
            "returned_date": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }


class MaintenanceTicketForm(forms.ModelForm):
    class Meta:
        model = MaintenanceTicket
        fields = [
            "asset",
            "title",
            "description",
            "priority",
            "status",
        ]
        labels = {
            "asset": "Équipement",
            "title": "Titre",
            "description": "Description",
            "priority": "Priorité",
            "status": "Statut",
        }
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }
