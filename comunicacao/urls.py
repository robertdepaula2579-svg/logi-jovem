


from django.urls import path
from . import views

app_name = 'comunicacao'

urlpatterns = [
    path(
        'painel/',
        views.painel_comunicacao,
        name='painel_comunicacao'
    ),

    path(
        'ocorrencia/criar/',
        views.criar_ocorrencia,
        name='criar_ocorrencia'
    ),

    path(
        'solicitacao/criar/',
        views.criar_solicitacao,
        name='criar_solicitacao'
    ),
]
