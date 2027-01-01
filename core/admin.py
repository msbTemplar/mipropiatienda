from django.contrib import admin
from .models import SiteSettings

@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ('nombre_tienda', 'email_contacto', 'telefono', 'whatsapp_numero')

    def has_add_permission(self, request):
        # Solo un registro
        if SiteSettings.objects.exists():
            return False
        return super().has_add_permission(request)
