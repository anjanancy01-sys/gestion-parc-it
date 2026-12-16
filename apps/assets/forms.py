from django import forms
from django.utils import timezone

from apps.assignments.models import Assignment
from apps.maintenance.models import MaintenanceTicket
from .models import Asset


class AssetChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return f"{obj.asset_tag} - {obj.name} ({obj.get_status_display()})"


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
            "wifi_ssid",
            "ip_address",
        ]


class AssignmentForm(forms.ModelForm):
    asset = AssetChoiceField(queryset=Asset.objects.all(), label="Équipement")

    class Meta:
        model = Assignment
        fields = ["asset", "employee", "assigned_date", "notes"]
        widgets = {
            "assigned_date": forms.DateInput(attrs={"type": "date"}),
        }

    def clean_asset(self):
        asset = self.cleaned_data.get("asset")
        if not asset:
            return asset

        if asset.status == Asset.Status.MAINTENANCE:
            raise forms.ValidationError(
                "Règle RG-03 : Cet équipement est actuellement en maintenance et ne peut pas être affecté."
            )
        if asset.status not in [Asset.Status.AVAILABLE, Asset.Status.ASSIGNED]:
            raise forms.ValidationError(
                "Règle RG-02 : Cet équipement est hors service ou réformé et ne peut plus être affecté."
            )
        return asset

    def save(self, commit=True):
        instance = super().save(commit=False)
        active_previous = Assignment.objects.filter(asset=instance.asset, is_active=True)
        if instance.pk:
            active_previous = active_previous.exclude(pk=instance.pk)
        for prev in active_previous:
            prev.is_active = False
            if not prev.returned_date:
                prev.returned_date = instance.assigned_date or timezone.localdate()
            prev.save()

        instance.is_active = True
        if commit:
            instance.save()
        return instance


class MaintenanceTicketForm(forms.ModelForm):
    class Meta:
        model = MaintenanceTicket
        fields = ["asset", "title", "description", "priority", "assigned_to"]
