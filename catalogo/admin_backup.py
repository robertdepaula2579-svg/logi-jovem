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
)


@admin.register(Filial)
class FilialAdmin(admin.ModelAdmin):
    list_display = ('nome', 'bairro', 'cidade')
    search_fields = ('nome', 'bairro', 'cidade')
    list_filter = ('cidade',)
    ordering = ('nome',)


@admin.register(Aprendiz)
class AprendizAdmin(admin.ModelAdmin):
    list_display = (
        'nome', 'matricula', 'usuario', 'telefone',
        'filial', 'setor', 'situacao',
    )
    search_fields = ('nome', 'matricula', 'telefone')
    list_filter = ('filial', 'setor', 'situacao')
    ordering = ('nome',)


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
    search_fields = ('nome', 'codigo_barras')
    list_filter = ('filial', 'data_cadastro')
    ordering = ('nome',)
    readonly_fields = ('quantidade_estoque', 'data_cadastro')


@admin.register(MovimentacaoEstoque)
class MovimentacaoEstoqueAdmin(admin.ModelAdmin):
    list_display = (
        'produto', 'tipo', 'quantidade',
        'responsavel', 'data_movimentacao',
    )
    search_fields = (
        'produto__nome', 'responsavel__username', 'observacao',
    )
    list_filter = ('tipo', 'data_movimentacao', 'responsavel')
    ordering = ('-data_movimentacao',)
    readonly_fields = (
        'produto', 'tipo', 'quantidade',
        'responsavel', 'data_movimentacao', 'observacao',
    )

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
