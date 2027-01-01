from .models import SiteSettings


def site_settings(request):
    try:
        return {'site_settings': SiteSettings.get_solo()}
    except Exception:
        # Durante migraciones iniciales o si la tabla no existe
        return {'site_settings': None}
