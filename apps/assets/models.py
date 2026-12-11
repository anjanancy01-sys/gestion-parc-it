from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Asset(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "AVAILABLE", "Disponible"
        ASSIGNED = "ASSIGNED", "Affecté"
        MAINTENANCE = "MAINTENANCE", "En maintenance"
        RETIRED = "RETIRED", "Hors service"

    asset_tag = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=150)
    brand = models.CharField(max_length=100, blank=True)
    model_name = models.CharField(max_length=100, blank=True)
    serial_number = models.CharField(max_length=120, unique=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="assets",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE,
    )
    location = models.CharField(max_length=120, blank=True, verbose_name="Emplacement")
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name="Adresse IP")
    wifi_ssid = models.CharField(max_length=100, blank=True, verbose_name="SSID Wi-Fi")
    purchase_date = models.DateField(null=True, blank=True)
    warranty_end = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.asset_tag} - {self.name}"
