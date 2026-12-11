from django.contrib import admin

from .models import Asset, Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "description")
    search_fields = ("name",)


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ("asset_tag", "name", "category", "status", "brand", "serial_number")
    list_filter = ("status", "category", "brand")
    search_fields = ("asset_tag", "name", "serial_number", "brand", "model_name")