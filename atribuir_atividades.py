from datetime import timedelta
from django.utils import timezone
from catalogo.models import Aprendiz, ModeloAtividade, Atividade

aprendiz = Aprendiz.objects.get(id=1)
modelos = ModeloAtividade.objects.filter(
    setor=aprendiz.setor,
    ativo=True
).order_by("ordem")

novas = 0
existentes = 0

for modelo in modelos:
    _, criado = Atividade.objects.get_or_create(
        aprendiz=aprendiz,
        modelo=modelo,
        defaults={
            "titulo": modelo.titulo,
            "descricao": modelo.descricao,
            "data": timezone.localdate() + timedelta(days=modelo.prazo_dias),
            "concluida": False,
        }
    )

    if criado:
        novas += 1
    else:
        existentes += 1

print("APRENDIZ:", aprendiz.nome)
print("SETOR:", aprendiz.get_setor_display())
print("NOVAS ATIVIDADES:", novas)
print("JÁ EXISTENTES:", existentes)
print("TOTAL DE ATIVIDADES:", Atividade.objects.filter(aprendiz=aprendiz).count())
