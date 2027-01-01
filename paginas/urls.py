# paginas/urls.py
from django.urls import path
from .views import contacto_view, ayuda_view, ayuda_pdf_view # Importa tu vista

app_name = 'paginas' # Define el namespace para esta app

urlpatterns = [
    path('contacto/', contacto_view, name='contacto'),
    path('ayuda/', ayuda_view, name='ayuda'),
    path('ayuda/pdf/', ayuda_pdf_view, name='ayuda_pdf'),
]