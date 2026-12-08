from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    path('catalogo/', include('catalogo.urls')),
    path('atividades/', include('atividades.urls')),
    path('localizacao/', include('localizacao.urls')),
    path('comunicacao/', include('comunicacao.urls')),
]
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