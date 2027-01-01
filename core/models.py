from django.db import models

# Create your models here.


class SiteSettings(models.Model):
    nombre_tienda = models.CharField(max_length=100, default='Ozaz Fashion')
    eslogan_footer = models.CharField(max_length=255, blank=True, default='Tu destino para descubrir productos con car?cter.')
    email_contacto = models.EmailField(blank=True, default='msb.duck@gmail.com')
    telefono = models.CharField(max_length=50, blank=True, default='')
    whatsapp_numero = models.CharField(max_length=30, blank=True, default='', help_text='Formato internacional sin +, ej: 212600000000')
    direccion = models.CharField(max_length=255, blank=True, default='Marruecos')
    horario = models.CharField(max_length=100, blank=True, default='Lun - Vie: 9:00 - 18:00')
    instagram_url = models.URLField(blank=True, default='')
    facebook_url = models.URLField(blank=True, default='')
    twitter_url = models.URLField(blank=True, default='')
    tiktok_url = models.URLField(blank=True, default='')

    class Meta:
        verbose_name = 'Configuraci?n del sitio'
        verbose_name_plural = 'Configuraci?n del sitio'

    def __str__(self):
        return 'Configuraci?n del sitio'

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj
