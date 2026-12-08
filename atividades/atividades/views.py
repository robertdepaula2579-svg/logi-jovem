from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db.models import Count, Q
from django.db import transaction, IntegrityError
from datetime import datetime, timedelta
from django.utils import timezone

from catalogo.models import Aprendiz, Atividade, Escala, Jornada, PausaJornada


@login_required
def painel_atividades(request):
    aprendiz = get_object_or_404(
        Aprendiz,
        usuario=request.user
    )

    atividades = Atividade.objects.filter(
        aprendiz=aprendiz
    ).order_by('data')

    atividades_pendentes_lista = atividades.filter(
        concluida=False
    ).order_by('data')

    atividades_concluidas_lista = atividades.filter(
        concluida=True
    ).order_by('-data_conclusao')

    escalas = Escala.objects.filter(
        aprendiz=aprendiz
    ).order_by('data')

    hoje = timezone.localdate()

    escalas_editaveis_ids = [
        escala.id
        for escala in escalas
        if escala.data > hoje
        and not Jornada.objects.filter(
            aprendiz=aprendiz,
            inicio__date=escala.data
        ).exists()
    ]
    inicio_semana = hoje - timedelta(days=hoje.weekday())
    fim_semana = inicio_semana + timedelta(days=6)

    escalas_semana = Escala.objects.filter(
        aprendiz=aprendiz,
        data__range=(inicio_semana, fim_semana)
    ).order_by('data')

    escalas_por_data = {
        escala.data: escala for escala in escalas_semana
    }

    semana_escala = []
    carga_semanal_minutos = 0

    for numero_dia in range(7):
        dia = inicio_semana + timedelta(days=numero_dia)
        escala_dia = escalas_por_data.get(dia)
        duracao_formatada = None

        if escala_dia:
            entrada = datetime.combine(dia, escala_dia.horario_entrada)
            saida = datetime.combine(dia, escala_dia.horario_saida)

            minutos = int((saida - entrada).total_seconds() // 60)
            minutos -= escala_dia.intervalo_minutos
            minutos = max(minutos, 0)

            carga_semanal_minutos += minutos
            horas, resto = divmod(minutos, 60)
            duracao_formatada = f'{horas}h {resto:02d}min'

        semana_escala.append({
            'data': dia,
            'escala': escala_dia,
            'duracao': duracao_formatada,
            'hoje': dia == hoje,
        })

    proximo_expediente = Escala.objects.filter(
        aprendiz=aprendiz,
        data__gte=hoje
    ).order_by('data').first()

    carga_horas, carga_minutos = divmod(carga_semanal_minutos, 60)
    carga_semanal_formatada = f'{carga_horas}h {carga_minutos:02d}min'

    resumo = Atividade.objects.filter(aprendiz=aprendiz).aggregate(
        total=Count('id'),
        concluidas=Count('id', filter=Q(concluida=True)),
        pendentes=Count('id', filter=Q(concluida=False)),
    )

    total_atividades = resumo['total']
    percentual_concluido = (
        round(resumo['concluidas'] * 100 / total_atividades)
        if total_atividades else 0
    )



    # PONTO ELETRONICO: total real da semana
    agora = timezone.now()

    inicio_semana_dt = timezone.make_aware(
        datetime.combine(inicio_semana, datetime.min.time())
    )
    fim_semana_dt = timezone.make_aware(
        datetime.combine(inicio_semana + timedelta(days=7), datetime.min.time())
    )

    jornadas_semana = Jornada.objects.filter(
        aprendiz=aprendiz,
        inicio__lt=fim_semana_dt
    ).filter(
        Q(fim__isnull=True) | Q(fim__gt=inicio_semana_dt)
    ).prefetch_related("pausas")

    total_segundos = 0

    for jornada in jornadas_semana:
        inicio_calculo = max(jornada.inicio, inicio_semana_dt)
        fim_jornada = jornada.fim or agora
        fim_calculo = min(fim_jornada, fim_semana_dt, agora)

        if fim_calculo <= inicio_calculo:
            continue

        segundos = (fim_calculo - inicio_calculo).total_seconds()

        for pausa in jornada.pausas.all():
            inicio_pausa = max(pausa.inicio, inicio_calculo)
            fim_pausa = min(pausa.fim or agora, fim_calculo)

            if fim_pausa > inicio_pausa:
                segundos -= (fim_pausa - inicio_pausa).total_seconds()

        total_segundos += max(segundos, 0)

    total_minutos_reais = int(total_segundos // 60)
    horas_reais, minutos_reais = divmod(total_minutos_reais, 60)
    carga_real_semanal_formatada = (
        f"{horas_reais}h {minutos_reais:02d}min"
    )

    jornada_aberta = Jornada.objects.filter(
        aprendiz=aprendiz,
        fim__isnull=True
    ).first()

    pausa_aberta = None
    if jornada_aberta:
        pausa_aberta = jornada_aberta.pausas.filter(
            fim__isnull=True
        ).first()

    if pausa_aberta:
        estado_jornada = "Em intervalo"
    elif jornada_aberta:
        estado_jornada = "Em expediente"
    else:
        estado_jornada = "Jornada encerrada"

    contexto = {
        'aprendiz': aprendiz,
        'carga_real_semanal_formatada': carga_real_semanal_formatada,
        'jornada_aberta': jornada_aberta,
        'pausa_aberta': pausa_aberta,
        'estado_jornada': estado_jornada,
        'atividades': atividades,
        'atividades_pendentes_lista': atividades_pendentes_lista,
        'atividades_concluidas_lista': atividades_concluidas_lista,
        'escalas': escalas,
        'escalas_editaveis_ids': escalas_editaveis_ids,
        'semana_escala': semana_escala,
        'inicio_semana': inicio_semana,
        'fim_semana': fim_semana,
        'proximo_expediente': proximo_expediente,
        'carga_semanal_formatada': carga_semanal_formatada,
        'total_atividades': total_atividades,
        'atividades_concluidas': resumo['concluidas'],
        'atividades_pendentes': resumo['pendentes'],
        'percentual_concluido': percentual_concluido,
    }

    return render(
        request,
        'atividades/painel.html',
        contexto
    )


@login_required
@require_POST
def concluir_atividade(request, atividade_id):
    aprendiz = get_object_or_404(
        Aprendiz,
        usuario=request.user
    )

    atividade = get_object_or_404(
        Atividade,
        id=atividade_id,
        aprendiz=aprendiz
    )

    if not atividade.concluida:
        atividade.concluir()

    return redirect('atividades:painel_atividades')
@login_required
def detalhe_escala(request, escala_id):
    aprendiz = get_object_or_404(
        Aprendiz,
        usuario=request.user
    )

    escala = get_object_or_404(
        Escala,
        id=escala_id,
        aprendiz=aprendiz
    )

    return render(
        request,
        'atividades/detalhe_escala.html',
        {'escala': escala}
    )

# =====================================================
# PONTO ELETRONICO - JORNADA DO APRENDIZ
# =====================================================

@login_required
@require_POST
def iniciar_jornada(request):
    aprendiz = get_object_or_404(Aprendiz, usuario=request.user)

    try:
        with transaction.atomic():
            aberta = Jornada.objects.filter(
                aprendiz=aprendiz,
                fim__isnull=True
            ).exists()

            if aberta:
                messages.warning(request, 'Você já possui uma jornada aberta.')
            else:
                Jornada.objects.create(
                    aprendiz=aprendiz,
                    inicio=timezone.now()
                )
                messages.success(request, 'Jornada iniciada com sucesso.')

    except IntegrityError:
        messages.warning(request, 'Já existe uma jornada aberta.')

    return redirect('atividades:painel_atividades')


@login_required
@require_POST
def iniciar_pausa(request):
    aprendiz = get_object_or_404(Aprendiz, usuario=request.user)

    jornada = Jornada.objects.filter(
        aprendiz=aprendiz,
        fim__isnull=True
    ).first()

    if not jornada:
        messages.error(request, 'Inicie sua jornada antes do intervalo.')
        return redirect('atividades:painel_atividades')

    try:
        with transaction.atomic():
            pausa_aberta = PausaJornada.objects.filter(
                jornada=jornada,
                fim__isnull=True
            ).exists()

            if pausa_aberta:
                messages.warning(request, 'Você já possui um intervalo aberto.')
            else:
                PausaJornada.objects.create(
                    jornada=jornada,
                    inicio=timezone.now()
                )
                messages.success(request, 'Intervalo iniciado.')

    except IntegrityError:
        messages.warning(request, 'Já existe um intervalo aberto.')

    return redirect('atividades:painel_atividades')


@login_required
@require_POST
def retornar_pausa(request):
    aprendiz = get_object_or_404(Aprendiz, usuario=request.user)

    jornada = Jornada.objects.filter(
        aprendiz=aprendiz,
        fim__isnull=True
    ).first()

    if not jornada:
        messages.error(request, 'Nenhuma jornada aberta foi encontrada.')
        return redirect('atividades:painel_atividades')

    pausa = PausaJornada.objects.filter(
        jornada=jornada,
        fim__isnull=True
    ).first()

    if not pausa:
        messages.warning(request, 'Não existe intervalo aberto.')
    else:
        pausa.fim = timezone.now()
        pausa.save(update_fields=['fim'])
        messages.success(request, 'Retorno do intervalo registrado.')

    return redirect('atividades:painel_atividades')


@login_required
@require_POST
def encerrar_jornada(request):
    aprendiz = get_object_or_404(Aprendiz, usuario=request.user)

    jornada = Jornada.objects.filter(
        aprendiz=aprendiz,
        fim__isnull=True
    ).first()

    if not jornada:
        messages.error(request, 'Nenhuma jornada aberta foi encontrada.')
        return redirect('atividades:painel_atividades')

    pausa_aberta = PausaJornada.objects.filter(
        jornada=jornada,
        fim__isnull=True
    ).exists()

    if pausa_aberta:
        messages.warning(
            request,
            'Registre seu retorno do intervalo antes de encerrar a jornada.'
        )
    else:
        jornada.fim = timezone.now()
        jornada.save(update_fields=['fim'])
        messages.success(request, 'Jornada encerrada com sucesso.')

    return redirect('atividades:painel_atividades')
