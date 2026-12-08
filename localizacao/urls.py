
from django.urls import path
from . import views

app_name = 'localizacao'

urlpatterns = [
    path(
        'buscar/',
        views.buscar_filiais,
        name='buscar_filiais'
    ),
]
