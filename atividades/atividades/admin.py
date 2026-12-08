
from django.contrib import admin

from catalogo.models import Atividade, Escala


@admin.register(Atividade)
class AtividadeAdmin(admin.ModelAdmin):

    list_display = (
        'titulo',
        'aprendiz',
        'data',
        'concluida',
        'data_conclusao',
    )

    search_fields = (
        'titulo',
        'descricao',
        'aprendiz__nome',
    )

    list_filter = (
        'concluida',
        'data',
    )

    ordering = ('data',)

    readonly_fields = (
        'concluida',
        'data_conclusao',
    )


@admin.register(Escala)
class EscalaAdmin(admin.ModelAdmin):

    list_display = (
        'aprendiz',
        'data',
        'horario_entrada',
        'horario_saida',
        'intervalo_minutos',
    )

    search_fields = ('aprendiz__nome',)

    list_filter = ('data',)

    ordering = ('data', 'horario_entrada')
