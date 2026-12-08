from datetime import timedelta

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

from catalogo.models import Aprendiz, ModeloAtividade, Atividade


@receiver(post_save, sender=Aprendiz)
def distribuir_atividades_por_setor(sender, instance, created, **kwargs):

    if not created or instance.situacao != 'ATIVO':
        return

    modelos = ModeloAtividade.objects.filter(
        setor=instance.setor,
        ativo=True
    ).order_by('ordem', 'titulo')

    hoje = timezone.localdate()

    for modelo in modelos:
        Atividade.objects.get_or_create(
            aprendiz=instance,
            modelo=modelo,
            defaults={
                'titulo': modelo.titulo,
                'descricao': modelo.descricao,
                'data': hoje + timedelta(days=modelo.prazo_dias),
                'concluida': False,
            }
        )
