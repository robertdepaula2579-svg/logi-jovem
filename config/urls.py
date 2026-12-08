
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', include('catalogo.urls')),

    path(
        'atividades/',
        include('atividades.atividades.urls', namespace='atividades')
    ),

    path('comunicacao/', include('comunicacao.urls')),

    path('localizacao/', include('localizacao.urls')),
]
