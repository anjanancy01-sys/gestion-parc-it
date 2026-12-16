from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path

from apps.assets.views import (
    asset_create,
    asset_delete,
    asset_detail,
    asset_update,
    assignment_close,
    assignment_create,
    dashboard,
    export_assets_csv,
    ticket_create,
    ticket_resolve,
)

urlpatterns = [
    path("connexion/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("deconnexion/", auth_views.LogoutView.as_view(next_page="login"), name="logout"),
    path("", dashboard, name="dashboard"),
    path("equipements/ajouter/", asset_create, name="asset_create"),
    path("equipements/<int:pk>/", asset_detail, name="asset_detail"),
    path("equipements/<int:pk>/modifier/", asset_update, name="asset_update"),
    path("equipements/<int:pk>/supprimer/", asset_delete, name="asset_delete"),
    path("equipements/export-csv/", export_assets_csv, name="export_assets_csv"),
    path("affectations/ajouter/", assignment_create, name="assignment_create"),
    path("affectations/<int:pk>/cloturer/", assignment_close, name="assignment_close"),
    path("maintenance/ajouter/", ticket_create, name="ticket_create"),
    path("maintenance/<int:pk>/resoudre/", ticket_resolve, name="ticket_resolve"),
    path("admin/", admin.site.urls),
]
