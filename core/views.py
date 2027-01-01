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


@login_required
def ayuda_admin_view(request):
    if not request.user.is_superuser:
        messages.error(request, 'No tienes permisos para acceder a esta secci?n.')
        return redirect('home')
    from urllib.parse import quote
    pdf_url = request.build_absolute_uri('/ayuda-admin/pdf/')
    whatsapp_text = (
        "Guía admin Ozaz Fashion (configuración de la web):\n" + pdf_url
    )
    numero = ''
    try:
        from core.models import SiteSettings
        numero = (SiteSettings.get_solo().whatsapp_numero or '').strip().replace('+','').replace(' ','')
    except Exception:
        pass
    if not numero:
        from django.conf import settings as djsettings
        numero = getattr(djsettings, 'STORE_WHATSAPP_NUMBER', '').strip()
    if numero:
        whatsapp_share_url = f"https://wa.me/{numero}?text={quote(whatsapp_text)}"
    else:
        whatsapp_share_url = f"https://wa.me/?text={quote(whatsapp_text)}"
    return render(request, 'core/ayuda_admin.html', {
        'pdf_url': pdf_url,
        'whatsapp_share_url': whatsapp_share_url,
    })


@login_required
def ayuda_admin_pdf_view(request):
    if not request.user.is_superuser:
        messages.error(request, 'No tienes permisos para acceder a esta sección.')
        return redirect('home')
    from django.http import HttpResponse
    from weasyprint import HTML

    html = r'''
    <html><head><meta charset="utf-8">
    <style>
      @page { size: A4; margin: 20mm 15mm; }
      body { font-family: DejaVu Sans, Arial, sans-serif; color:#1c1c1a; font-size:10.5pt; line-height:1.5; }
      h1 { color:#1f6f5c; font-size:22pt; margin:0 0 6px; }
      h2 { font-size:13pt; margin:16px 0 6px; color:#1c1c1a; }
      p, li { font-size:10pt; }
      .box { background:#e7f2ee; padding:10px 12px; border-radius:8px; margin:10px 0; }
      .muted { color:#666; }
      ul { margin:6px 0 10px 18px; }
      code { background:#f3f0ea; padding:1px 4px; border-radius:4px; }
    </style></head><body>
      <h1>Guía de administración - Ozaz Fashion</h1>
      <p class="muted">Solo para administradora/superusuario. Aquí está dónde configurar todo.</p>

      <div class="box"><strong>Importante:</strong> la hermana/admin puede cambiar textos y datos desde el panel, sin tocar código.</div>
      
      <h2>1) Datos de la web (pie de página, contacto, WhatsApp)</h2>
      <ul>
        <li>Entra en <strong>/admin/</strong> con tu usuario superadmin.</li>
        <li>Ve a <strong>Core &gt; Configuración del sitio</strong>.</li>
        <li>Aquí puedes cambiar: nombre tienda, texto del pie, email, teléfono, WhatsApp, dirección, horario y redes sociales (Instagram/Facebook/Twitter/TikTok).</li>
        <li>WhatsApp: poner número internacional sin + (ej. 212XXXXXXXXX).</li>
      </ul>

      <h2>2) Productos / categorías / marcas / fotos</h2>
      <ul>
        <li>Desde el menú de administración de la web (arriba a la derecha, con tu usuario) o desde <strong>/admin/</strong>.</li>
        <li>Gestionar productos, categorías, marcas, variaciones e imágenes.</li>
      </ul>

      <h2>3) Pedidos</h2>
      <ul>
        <li>Ver pedidos en <strong>/admin/pedidos/pedido/</strong>.</li>
        <li>Desde aquí puedes abrir la confirmación del pedido y usar el botón de WhatsApp.</li>
        <li>Los clientes registrados ven sus pedidos en "Mi perfil y pedidos".</li>
        <li>Los clientes sin cuenta pueden consultar con "Consultar pedido" (número de pedido + email).</li>
      </ul>

      <h2>4) Copia de seguridad (backup)</h2>
      <ul>
        <li>Menú admin &gt; <strong>Copia de seguridad (backup)</strong> o <strong>/backup/</strong>.</li>
        <li>Genera ZIP con base de datos + fotos y lo envía por email.</li>
        <li>Se puede añadir un correo extra antes de enviar.</li>
      </ul>

      <h2>5) Ayuda para clientes</h2>
      <ul>
        <li>Página pública: <strong>/paginas/ayuda/</strong> (menú "Ayuda").</li>
        <li>Tiene guía en español/francés y se puede descargar en PDF o compartir por WhatsApp.</li>
      </ul>

      <h2>6) Recomendación</h2>
      <ul>
        <li>No tocar código para cambios normales.</li>
        <li>Hacer backups de vez en cuando desde /backup/.</li>
      </ul>
    </body></html>
    '''
    pdf = HTML(string=html).write_pdf()
    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="guia-admin-ozaz-fashion.pdf"'
    return response
