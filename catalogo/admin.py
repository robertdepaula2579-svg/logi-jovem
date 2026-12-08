from django.contrib import admin
from catalogo.models import (
    Filial,
    Aprendiz,
    Orientacao,
    Produto,
    MovimentacaoEstoque,
    Atividade,
    ModeloAtividade,
    Escala,
    Candidatura,
)


@admin.register(Filial)
class FilialAdmin(admin.ModelAdmin):
    list_display = ('nome', 'bairro', 'cidade', 'endereco')
    search_fields = ('nome', 'bairro', 'cidade', 'endereco')
    list_filter = ('cidade', 'bairro')
    ordering = ('cidade', 'bairro', 'nome')
    list_per_page = 30


@admin.register(Aprendiz)
class AprendizAdmin(admin.ModelAdmin):
    list_display = (
        'nome', 'matricula', 'usuario', 'telefone',
        'filial', 'setor', 'situacao',
    )
    search_fields = (
        'nome', 'matricula', 'telefone',
        'usuario__username', 'filial__nome',
    )
    list_filter = ('filial', 'setor', 'situacao')
    ordering = ('nome',)
    list_per_page = 30


@admin.register(Orientacao)
class OrientacaoAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'setor', 'ordem', 'ativo')
    search_fields = ('titulo', 'conteudo')
    list_filter = ('setor', 'ativo')
    ordering = ('setor', 'ordem')


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = (
        'nome', 'codigo_barras', 'filial',
        'quantidade_estoque', 'preco', 'data_cadastro',
    )
    search_fields = (
        'nome', 'codigo_barras', 'filial__nome',
        'filial__cidade', 'filial__bairro',
    )
    list_filter = ('filial', 'data_cadastro')
    ordering = ('filial__nome', 'nome')
    readonly_fields = ('quantidade_estoque', 'data_cadastro')
    list_select_related = ('filial',)
    list_per_page = 50
    date_hierarchy = 'data_cadastro'


@admin.register(MovimentacaoEstoque)
class MovimentacaoEstoqueAdmin(admin.ModelAdmin):
    list_display = (
        'produto', 'mostrar_filial', 'tipo', 'quantidade',
        'responsavel', 'data_movimentacao',
    )
    search_fields = (
        'produto__nome', 'produto__codigo_barras',
        'produto__filial__nome',
        'responsavel__username', 'observacao',
    )
    list_filter = (
        'tipo', 'produto__filial', 'data_movimentacao',
    )
    ordering = ('-data_movimentacao',)
    readonly_fields = (
        'produto', 'tipo', 'quantidade',
        'responsavel', 'data_movimentacao', 'observacao',
    )
    list_select_related = ('produto', 'produto__filial', 'responsavel')
    date_hierarchy = 'data_movimentacao'
    list_per_page = 50

    @admin.display(description='Filial', ordering='produto__filial__nome')
    def mostrar_filial(self, obj):
        return obj.produto.filial

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Atividade)
class AtividadeAdmin(admin.ModelAdmin):
    list_display = (
        'titulo', 'aprendiz', 'data', 'concluida', 'data_conclusao',
    )
    search_fields = ('titulo', 'descricao', 'aprendiz__nome')
    list_filter = ('concluida', 'data')
    ordering = ('data', 'titulo')
    readonly_fields = ('data_conclusao',)


@admin.register(Escala)
class EscalaAdmin(admin.ModelAdmin):
    list_display = (
        'aprendiz', 'data', 'horario_entrada',
        'horario_saida', 'intervalo_minutos',
    )
    search_fields = ('aprendiz__nome', 'aprendiz__matricula')
    list_filter = ('data',)
    ordering = ('data', 'horario_entrada')


@admin.register(ModeloAtividade)
class ModeloAtividadeAdmin(admin.ModelAdmin):
    list_display = (
        'titulo', 'setor', 'prazo_dias', 'ordem', 'ativo'
    )
    search_fields = ('titulo', 'descricao')
    list_filter = ('setor', 'ativo')
    ordering = ('setor', 'ordem', 'titulo')
    list_per_page = 25

from django.urls import reverse
from django.utils.html import format_html


@admin.register(Candidatura)
class CandidaturaAdmin(admin.ModelAdmin):
    list_display = (
        'nome',
        'filial',
        'telefone',
        'email',
        'status',
        'data_envio',
        'link_curriculo',
    )

    list_filter = ('status', 'filial', 'data_envio')
    search_fields = ('nome', 'email', 'telefone', 'filial__nome')
    ordering = ('-data_envio',)
    list_editable = ('status',)
    list_per_page = 25

    readonly_fields = (
        'filial',
        'nome',
        'telefone',
        'email',
        'curriculo',
        'mensagem',
        'data_envio',
    )

    fields = (
        'filial',
        'nome',
        'telefone',
        'email',
        'mensagem',
        'status',
        'data_envio',
        'link_curriculo',
    )

    @admin.display(description='Currículo')
    def link_curriculo(self, obj):
        url = reverse(
            'catalogo:candidatura_baixar',
            args=[obj.pk]
        )
        return format_html(
            '<a href="{}">Baixar PDF</a>',
            url
        )

    def has_add_permission(self, request):
        return False

