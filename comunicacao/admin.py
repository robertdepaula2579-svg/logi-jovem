
from django.contrib import admin
from catalogo.models import Orientacao
from catalogo.models import (
    Aviso,
    Ocorrencia,
    Solicitacao,
)


@admin.register(Aviso)
class AvisoAdmin(admin.ModelAdmin):

    list_display = (
        'titulo',
        'filial',
        'categoria',
        'prioridade',
        'data_publicacao',
        'data_validade',
        'ativo',
    )

    search_fields = (
        'titulo',
        'mensagem',
        'filial__nome',
        'filial__bairro',
    )

    list_filter = (
        'categoria',
        'prioridade',
        'ativo',
        'filial',
        'data_publicacao',
    )

    ordering = ('-data_publicacao',)

    readonly_fields = (
        'data_publicacao',
    )


@admin.register(Ocorrencia)
class OcorrenciaAdmin(admin.ModelAdmin):

    list_display = (
        'titulo',
        'aprendiz',
        'categoria',
        'status',
        'data_registro',
        'data_atualizacao',
    )

    search_fields = (
        'titulo',
        'descricao',
        'aprendiz__nome',
        'aprendiz__matricula',
    )

    list_filter = (
        'categoria',
        'status',
        'data_registro',
    )

    ordering = ('-data_registro',)

    readonly_fields = (
        'aprendiz',
        'data_registro',
        'data_atualizacao',
    )

    fieldsets = (
        ('Informações da ocorrência', {
            'fields': (
                'aprendiz',
                'titulo',
                'descricao',
                'categoria',
            )
        }),
        ('Atendimento', {
            'fields': (
                'status',
                'resposta',
            )
        }),
        ('Datas', {
            'fields': (
                'data_registro',
                'data_atualizacao',
            )
        }),
    )



@admin.register(Solicitacao)
class SolicitacaoAdmin(admin.ModelAdmin):

    list_display = (
        'titulo',
        'aprendiz',
        'tipo',
        'status',
        'data_solicitacao',
        'data_atualizacao',
    )

    search_fields = (
        'titulo',
        'descricao',
        'aprendiz__nome',
        'aprendiz__matricula',
    )

    list_filter = (
        'tipo',
        'status',
        'data_solicitacao',
    )

    ordering = ('-data_solicitacao',)

    readonly_fields = (
        'aprendiz',
        'data_solicitacao',
        'data_atualizacao',
    )

    fieldsets = (
        ('Dados da solicitação', {
            'fields': (
                'aprendiz',
                'titulo',
                'tipo',
                'descricao',
            )
        }),
        ('Atendimento', {
            'fields': (
                'status',
                'resposta',
            )
        }),
        ('Datas', {
            'fields': (
                'data_solicitacao',
                'data_atualizacao',
            )
        }),
    )

