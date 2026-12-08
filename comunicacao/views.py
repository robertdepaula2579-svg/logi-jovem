from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from django.http import HttpResponseForbidden

from catalogo.models import (
    Aprendiz,
    Aviso,
    Ocorrencia,
    Solicitacao,
)

from .forms import OcorrenciaForm, SolicitacaoForm


@login_required
def painel_comunicacao(request):
    aprendiz = Aprendiz.objects.filter(
        usuario=request.user
    ).first()

    if aprendiz is None:
        return HttpResponseForbidden(
            'Sua conta não está vinculada a um aprendiz.'
        )

    hoje = timezone.localdate()

    avisos = Aviso.objects.filter(
        filial=aprendiz.filial,
        ativo=True
    ).filter(
        Q(data_validade__isnull=True)
        | Q(data_validade__gte=hoje)
    ).order_by('-data_publicacao')

    ocorrencias = Ocorrencia.objects.filter(
        aprendiz=aprendiz
    ).order_by('-data_registro')

    solicitacoes = Solicitacao.objects.filter(
        aprendiz=aprendiz
    ).order_by('-data_solicitacao')

    contexto = {
        'aprendiz': aprendiz,
        'avisos': avisos,
        'ocorrencias': ocorrencias,
        'solicitacoes': solicitacoes,
    }

    return render(
        request,
        'comunicacao/painel.html',
        contexto
    )


@login_required
def criar_ocorrencia(request):
    aprendiz = Aprendiz.objects.filter(
        usuario=request.user
    ).first()

    if aprendiz is None:
        messages.error(
            request,
            'Sua conta não está vinculada a um aprendiz.'
        )
        return redirect('logout')

    if request.method == 'POST':
        form = OcorrenciaForm(request.POST)

        if form.is_valid():
            ocorrencia = form.save(commit=False)
            ocorrencia.aprendiz = aprendiz
            ocorrencia.save()

            messages.success(
                request,
                'Ocorrência registrada com sucesso.'
            )

            return redirect(
                'comunicacao:painel_comunicacao'
            )
    else:
        form = OcorrenciaForm()

    return render(
        request,
        'comunicacao/criar_ocorrencia.html',
        {'form': form}
    )


@login_required
def criar_solicitacao(request):
    aprendiz = Aprendiz.objects.filter(
        usuario=request.user
    ).first()

    if aprendiz is None:
        messages.error(
            request,
            'Sua conta não está vinculada a um aprendiz.'
        )
        return redirect('logout')

    if request.method == 'POST':
        form = SolicitacaoForm(request.POST)

        if form.is_valid():
            solicitacao = form.save(commit=False)
            solicitacao.aprendiz = aprendiz
            solicitacao.save()

            messages.success(
                request,
                'Solicitação enviada com sucesso.'
            )

            return redirect(
                'comunicacao:painel_comunicacao'
            )
    else:
        form = SolicitacaoForm()

    return render(
        request,
        'comunicacao/criar_solicitacao.html',
        {'form': form}
    )
