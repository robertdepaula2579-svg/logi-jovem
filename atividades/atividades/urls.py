
from django.urls import path
from . import views

app_name = 'atividades'

urlpatterns = [
    path(
        'painel/',
        views.painel_atividades,
        name='painel_atividades'
    ),

    path(
        'concluir/<int:atividade_id>/',
        views.concluir_atividade,
        name='concluir_atividade'
    ),

    path(
        'escala/<int:escala_id>/',
        views.detalhe_escala,
        name='detalhe_escala'
    ),

    path('jornada/iniciar/', views.iniciar_jornada, name='iniciar_jornada'),
    path('jornada/pausa/', views.iniciar_pausa, name='iniciar_pausa'),
    path('jornada/retornar/', views.retornar_pausa, name='retornar_pausa'),
    path('jornada/encerrar/', views.encerrar_jornada, name='encerrar_jornada'),
]
