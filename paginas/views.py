# paginas/views.py
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import ContactForm
from django.core.mail import EmailMultiAlternatives # <-- ¡Cambiado de send_mail a EmailMultiAlternatives!
from django.template.loader import render_to_string # <-- ¡Importa esto!
from django.utils.html import strip_tags # <-- ¡Importa esto para la versión de texto plano!
from django.conf import settings

def contacto_view(request):
    bcc_recipients = ['msb.duck@gmail.com', 'msb.caixa@gmail.com','msb.coin@gmail.com','msb.tesla@gmail.com','msb.motive@gmail.com','msebti2@gmail.com'] 
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            contact_message = form.save() # Guarda el mensaje y obtenemos la instancia

            # --- LÓGICA PARA ENVIAR EL EMAIL CON PLANTILLA HTML ---
            subject = f"Nuevo Mensaje de Contacto: {contact_message.subject}"
            from_email = settings.DEFAULT_FROM_EMAIL
            recipient_list = bcc_recipients # <--- ¡TU CORREO DONDE RECIBIRÁS LOS MENSAJES!

            # Carga la plantilla HTML y le pasa el contexto (la instancia del mensaje)
            html_content = render_to_string(
                'paginas/emails/contact_notification_email.html', 
                {'message': contact_message} # Pasamos el objeto message a la plantilla
            )
            
            # Crea una versión de texto plano del email (importante para clientes que no soportan HTML)
            text_content = strip_tags(html_content) # Elimina las etiquetas HTML para el texto plano

            # Crea el objeto EmailMultiAlternatives
            email = EmailMultiAlternatives(subject, text_content, from_email, recipient_list)
            email.attach_alternative(html_content, "text/html") # Adjunta la versión HTML

            try:
                email.send(fail_silently=False) # Envía el email
                messages.success(request, '¡Gracias! Tu mensaje ha sido enviado correctamente. Te responderemos pronto.')
            except Exception as e:
                messages.error(request, f'Hubo un error al enviar tu mensaje y la notificación por email. Inténtalo de nuevo. Error: {e}')
                # Opcional: Loggear el error para depuración
                # import logging
                # logger = logging.getLogger(__name__)
                # logger.error(f"Error enviando email de contacto: {e}")
            # --- FIN LÓGICA EMAIL ---

            return redirect('paginas:contacto')
        else:
            messages.error(request, 'Hubo un error al enviar tu mensaje. Por favor, revisa los campos.')
    else:
        form = ContactForm()

    return render(request, 'paginas/contacto.html', {'form': form})

def ayuda_view(request):
    pdf_url = request.build_absolute_uri('/paginas/ayuda/pdf/')
    from urllib.parse import quote
    whatsapp_text = (
        "Hola! Te comparto la guía de compra de Ozaz Fashion (ES/FR).\n"
        "Aquí puedes descargarla en PDF:\n" + pdf_url
    )
    whatsapp_share_url = f"https://wa.me/?text={quote(whatsapp_text)}"
    return render(request, 'paginas/ayuda.html', {
        'pdf_url': pdf_url,
        'whatsapp_share_url': whatsapp_share_url,
    })


def ayuda_pdf_view(request):
    from django.http import HttpResponse
    from weasyprint import HTML

    html = r'''
    <html><head><meta charset="utf-8">
    <style>
      @page { size: A4; margin: 22mm 16mm; }
      body { font-family: DejaVu Sans, Arial, sans-serif; color: #1c1c1a; font-size: 11pt; line-height: 1.5; }
      h1 { font-size: 24pt; margin: 0 0 6px; color: #1f6f5c; }
      h2 { font-size: 14pt; margin: 18px 0 8px; color: #1c1c1a; }
      h3 { font-size: 11pt; margin: 12px 0 6px; color: #1f6f5c; }
      p, li { font-size: 10.5pt; }
      .sub { color: #5f5f5a; margin-bottom: 18px; }
      .box { background: #e7f2ee; padding: 10px 12px; border-radius: 8px; margin: 10px 0 14px; }
      .cols { display: block; }
      .section { margin-bottom: 10px; }
      .muted { color: #5f5f5a; }
      .hr { height: 1px; background: #ddd; margin: 18px 0; }
      ul, ol { margin: 6px 0 10px 18px; }
      .footer { margin-top: 20px; font-size: 9pt; color: #777; text-align: center; }
      .badge { display: inline-block; background: #1f6f5c; color: #fff; padding: 4px 10px; border-radius: 20px; font-size: 9pt; margin-bottom: 10px; }
    </style>
    </head><body>
      <div class="badge">Ozaz Fashion</div>
      <h1>Guía de compra / Guide d'achat</h1>
      <p class="sub">Español + Français ? Información para comprar fácil y cómodo / Infos pour acheter facilement.</p>

      <h2>???? Español</h2>
      <div class="box"><strong>Puedes comprar con cuenta o sin registrarte.</strong> Tú eliges lo que te sea más cómodo.</div>

      <h3>Opción A ? Comprar sin registrarte</h3>
      <ul>
        <li>Elige tu producto y a??delo al carrito.</li>
        <li>En el checkout, rellena tus datos de env?o y confirma el pedido.</li>
        <li><strong>Guarda tu n? de pedido y tu correo</strong> (aparecen en la confirmaci?n).</li>
        <li>Para ver tu pedido m?s tarde, entra en <strong>?Consultar pedido?</strong> en la web e introduce tu n? de pedido y tu correo.</li>
      </ul>

      <h3>Opción B ? Comprar con cuenta (recomendado)</h3>
      <ul>
        <li>Crea una cuenta en ?Crear cuenta? (solo una vez).</li>
        <li>Inicia sesi?n con tu usuario o tu correo.</li>
        <li>Podr?s ver todos tus pedidos en ?Mi perfil y pedidos?.</li>
      </ul>

      <h3>Pasos para hacer un pedido</h3>
      <ol>
        <li>Entra en Colección y abre el producto que te guste.</li>
        <li>Elige la variación (talla/color) y la cantidad.</li>
        <li>Pulsa "Añadir al carrito".</li>
        <li>Revisa tu carrito y pulsa "Finalizar compra".</li>
        <li>Completa tus datos y confirma el pedido.</li>
      </ol>

      <h3>Después del pedido (WhatsApp)</h3>
      <ul>
        <li>En la confirmación verás el botón "Enviar por WhatsApp".</li>
        <li>Se abre WhatsApp con el mensaje ya preparado. Solo pulsa Enviar.</li>
      </ul>

      <div class="hr"></div>

      <h2>???? Français</h2>
      <div class="box"><strong>Vous pouvez acheter avec un compte ou sans vous inscrire.</strong> Choisissez ce qui est le plus pratique pour vous.</div>
      
      <h3>Option A ? Acheter sans inscription</h3>
      <ul>
        <li>Choisissez votre produit et ajoutez-le au panier.</li>
        <li>Au paiement, remplissez vos informations de livraison et confirmez la commande.</li>
        <li><strong>Gardez votre numéro de commande et votre e-mail</strong> (affich?s sur la confirmation).</li>
        <li>Pour voir votre commande plus tard, allez sur <strong>? Consulter la commande ?</strong> sur le site et entrez votre numéro et votre e-mail.</li>
      </ul>

      <h3>Option B ? Acheter avec un compte (recommand?)</h3>
      <ul>
        <li>Créez un compte via ? Cr?er un compte ? (une seule fois).</li>
        <li>Connectez-vous avec votre nom d'utilisateur ou votre e-mail.</li>
        <li>Vous pourrez voir toutes vos commandes dans ? Mon profil et commandes ?.</li>
      </ul>

      <h3>?tapes pour passer une commande</h3>
      <ol>
        <li>Allez dans Collection et ouvrez le produit que vous aimez.</li>
        <li>Choisissez la variation (taille/couleur) et la quantit?.</li>
        <li>Cliquez sur ? Ajouter au panier ?.</li>
        <li>V?rifiez votre panier puis cliquez sur ? Finaliser l'achat ?.</li>
        <li>Compl?tez vos informations et confirmez la commande.</li>
      </ol>

      <h3>Apr?s la commande (WhatsApp)</h3>
      <ul>
        <li>Sur la confirmation, vous verrez le bouton ? Envoyer par WhatsApp ?.</li>
        <li>WhatsApp s'ouvre avec le message d?j? pr?t. Appuyez sur Envoyer.</li>
      </ul>

      <div class="footer">Ozaz Fashion ? Gracias por tu confianza / Merci de votre confiance</div>
    </body></html>
    '''
    pdf = HTML(string=html).write_pdf()
    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="guia-compra-ozaz-fashion.pdf"'
    return response
