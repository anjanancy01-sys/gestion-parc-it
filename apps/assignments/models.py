from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

from apps.accounts.models import UserProfile
from apps.assets.models import Asset


class Assignment(models.Model):
    asset = models.ForeignKey(
        Asset,
        on_delete=models.CASCADE,
        related_name="assignments",
        verbose_name="Équipement",
    )
    employee = models.ForeignKey(
        UserProfile,
        on_delete=models.CASCADE,
        related_name="assignments",
        verbose_name="Employé",
    )
    assigned_date = models.DateField(default=timezone.now, verbose_name="Date d'affectation")
    returned_date = models.DateField(null=True, blank=True, verbose_name="Date de retour")
    is_active = models.BooleanField(default=True, verbose_name="Affectation active")
    notes = models.TextField(blank=True, verbose_name="Notes")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Créé le")

    class Meta:
        ordering = ["-assigned_date", "-id"]
        verbose_name = "Affectation"
        verbose_name_plural = "Affectations"

    def __str__(self):
        return f"{self.asset.asset_tag} -> {self.employee}"


@receiver(post_save, sender=Assignment)
def sync_asset_status_on_assignment_save(sender, instance, **kwargs):
    asset = instance.asset
    if asset.status == Asset.Status.MAINTENANCE:
        return

    if instance.is_active and not instance.returned_date:
        if asset.status != Asset.Status.ASSIGNED:
            asset.status = Asset.Status.ASSIGNED
            asset.save(update_fields=["status"])
    else:
        has_other_active = Assignment.objects.filter(
            asset=asset,
            is_active=True,
            returned_date__isnull=True,
        ).exists()
        target_status = Asset.Status.ASSIGNED if has_other_active else Asset.Status.AVAILABLE
        if asset.status != target_status:
            asset.status = target_status
            asset.save(update_fields=["status"])
