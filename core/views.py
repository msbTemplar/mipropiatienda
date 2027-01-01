# core/views.py
import os
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import EmailMessage
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render

from productos.models import Producto  # Importa tu modelo Producto


def home(request):
    # Obtener algunos productos destacados para mostrar en la pagina de inicio
    productos_destacados = Producto.objects.filter(es_destacado=True, disponible=True)[:8]
    context = {
        'productos_destacados': productos_destacados
    }
    return render(request, 'home.html', context)


@login_required
def backup_site(request):
    if not request.user.is_superuser:
        messages.error(request, 'No tienes permisos para acceder a esta seccion.')
        return redirect('home')

    configured_recipients = [e.strip() for e in getattr(settings, 'BACKUP_EMAIL_RECIPIENTS', []) if e and e.strip()]

    if request.method == 'POST':
        extra_email = (request.POST.get('extra_email') or '').strip()
        recipients = list(configured_recipients)

        if extra_email:
            try:
                validate_email(extra_email)
            except ValidationError:
                messages.error(request, 'El correo adicional no es valido.')
                return render(request, 'core/backup.html', {
                    'configured_recipients': configured_recipients,
                    'extra_email': extra_email,
                })
            if extra_email not in recipients:
                recipients.append(extra_email)

        # Limpiar vacios por seguridad
        recipients = [r.strip() for r in recipients if r and str(r).strip()]

        if not recipients:
            messages.error(request, 'No hay destinatarios configurados. Anade al menos un correo.')
            return render(request, 'core/backup.html', {
                'configured_recipients': configured_recipients,
                'extra_email': extra_email,
            })

        db_path = Path(settings.DATABASES['default']['NAME'])
        media_root = Path(settings.MEDIA_ROOT)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        zip_name = f'backup_ozaz_{timestamp}.zip'

        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                zip_path = Path(tmpdir) / zip_name
                with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
                    if db_path.exists():
                        zf.write(db_path, arcname=f'db/{db_path.name}')
                    else:
                        messages.error(request, f'No se encontro la base de datos en {db_path}.')
                        return render(request, 'core/backup.html', {
                            'configured_recipients': configured_recipients,
                            'extra_email': extra_email,
                        })

                    if media_root.exists():
                        for root, _dirs, files in os.walk(media_root):
                            for filename in files:
                                full_path = Path(root) / filename
                                rel = full_path.relative_to(media_root.parent)
                                zf.write(full_path, arcname=str(rel).replace('\\\\', '/'))

                size_mb = zip_path.stat().st_size / (1024 * 1024)
                subject = f'Copia de seguridad Ozaz Fashion - {datetime.now().strftime("%d/%m/%Y %H:%M")}'
                body = (
                    'Hola,\\n\\n'
                    'Se adjunta la copia de seguridad solicitada desde Ozaz Fashion.\\n\\n'
                    f'Fecha: {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}\\n'
                    f'Incluye: base de datos ({db_path.name}) y archivos de media (fotos).\\n'
                    f'Tamano del ZIP: {size_mb:.2f} MB\\n'
                    f'Solicitado por: {request.user.username}\\n\\n'
                    'Un saludo,\\n'
                    'Ozaz Fashion'
                )

                email = EmailMessage(
                    subject=subject,
                    body=body,
                    from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', None),
                    to=recipients,
                )
                email.attach_file(str(zip_path))
                email.send(fail_silently=False)

            messages.success(
                request,
                f'Copia de seguridad enviada correctamente ({size_mb:.2f} MB) a: {", ".join(recipients)}'
            )
            return redirect('backup_site')

        except Exception as e:
            messages.error(request, f'No se pudo crear o enviar la copia de seguridad: {e}')
            return render(request, 'core/backup.html', {
                'configured_recipients': configured_recipients,
                'extra_email': extra_email,
            })

    return render(request, 'core/backup.html', {
        'configured_recipients': configured_recipients,
        'extra_email': '',
    })
