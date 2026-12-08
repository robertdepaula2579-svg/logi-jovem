from django.urls import path
from django.contrib.auth import views as auth_views
from django.views.generic import RedirectView
from . import views

app_name = 'catalogo'

urlpatterns = [
    path(
        'login/',
        auth_views.LoginView.as_view(template_name='core/login.html'),
        name='login'
    ),
    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),
    path(
        'cadastro/',
        views.cadastro_aprendiz,
        name='cadastro'
    ),
    path(
        '',
        auth_views.LoginView.as_view(template_name='core/login.html'),
        name='entrada'
    ),
    path(
        'filial/<int:filial_id>/enviar-curriculo/',
        views.enviar_curriculo,
        name='candidatura_enviar'
    ),
    path(
        'candidaturas/<int:candidatura_id>/baixar/',
        views.baixar_curriculo,
        name='candidatura_baixar'
    ),    path('painel/', views.home, name='home'),
    path(
        'filiais/',
        RedirectView.as_view(
            pattern_name='localizacao:buscar_filiais',
            permanent=False
        ),
        name='filiais'
    ),
    path('produtos/', views.listar_produtos, name='produtos'),
    path(
        'estoque/movimentar/',
        views.movimentar_estoque,
        name='estoque_movimentar'
    ),
    path('orientacoes/', views.listar_orientacoes, name='orientacoes'),
    path('escala/nova/', views.criar_escala, name='escala_criar'),
    path('escala/<int:escala_id>/editar/', views.editar_escala, name='escala_editar'),
    path('escala/<int:escala_id>/excluir/', views.excluir_escala, name='escala_excluir'),
]

