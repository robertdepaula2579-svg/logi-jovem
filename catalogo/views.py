from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponseForbidden, FileResponse
from django.db.models import Q
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.contrib.auth import login
from django.db import transaction, IntegrityError
from django.utils import timezone
from django.views.decorators.http import require_POST

from catalogo.forms import CadastroAprendizForm, EscalaForm, MovimentacaoEstoqueForm, CandidaturaForm

from catalogo.models import Filial, Aprendiz, Produto, Orientacao, Escala, Jornada, MovimentacaoEstoque, Candidatura


@login_required
def home(request):
    aprendiz = Aprendiz.objects.filter(usuario=request.user).first()
    return render(request, 'home.html', {'aprendiz': aprendiz})


def listar_filiais(request):
    bairro = request.GET.get('bairro', '').strip()

    filiais = Filial.objects.all().order_by('nome')

    if bairro:
        filiais = filiais.filter(bairro__icontains=bairro)

    return render(request, 'catalogo/filiais.html', {
        'filiais': filiais,
        'bairro_pesquisado': bairro,
    })


@login_required
def listar_produtos(request):
    aprendiz = Aprendiz.objects.filter(
        usuario=request.user
    ).select_related('filial').first()

    if aprendiz is None:
        return HttpResponseForbidden(
            'Sua conta nÃ£o estÃ¡ vinculada a um aprendiz.'
        )

    pesquisa = request.GET.get('q', '').strip()

    produtos = Produto.objects.filter(
        filial=aprendiz.filial
    ).order_by('nome')

    if pesquisa:
        produtos = produtos.filter(
            Q(nome__icontains=pesquisa)
            | Q(codigo_barras__icontains=pesquisa)
        )

    formulario_estoque = MovimentacaoEstoqueForm(
        filial=aprendiz.filial
    )

    historico_estoque = MovimentacaoEstoque.objects.filter(
        produto__filial=aprendiz.filial
    ).select_related(
        'produto', 'responsavel'
    )[:30]

    return render(request, 'catalogo/produtos.html', {
        'aprendiz': aprendiz,
        'produtos': produtos,
        'pesquisa': pesquisa,
        'formulario_estoque': formulario_estoque,
        'historico_estoque': historico_estoque,
    })


@login_required
def listar_orientacoes(request):
    aprendiz = Aprendiz.objects.filter(
        usuario=request.user
    ).first()

    if aprendiz is None:
        return HttpResponseForbidden(
            'Sua conta nÃ£o estÃ¡ vinculada a um aprendiz.'
        )

    orientacoes = Orientacao.objects.filter(
        ativo=True
    ).filter(
        Q(setor=aprendiz.setor) | Q(setor='GERAL')
    ).order_by('setor', 'ordem', 'titulo')

    return render(request, 'catalogo/orientacoes.html', {
        'aprendiz': aprendiz,
        'orientacoes': orientacoes,
    })


def cadastro_aprendiz(request):
    if request.method == 'POST':
        form = CadastroAprendizForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                usuario = form.save()

            login(request, usuario)
            messages.success(request, 'Sua conta foi criada com sucesso!')
            return redirect('catalogo:home')
    else:
        form = CadastroAprendizForm()

    return render(request, 'core/cadastro.html', {
        'form': form,
    })


# =====================================================
# GERENCIAMENTO DA ESCALA DO APRENDIZ
# =====================================================

def jornada_registrada_na_data(aprendiz, data):
    return Jornada.objects.filter(
        aprendiz=aprendiz,
        inicio__date=data
    ).exists()


@login_required
def criar_escala(request):
    aprendiz = Aprendiz.objects.filter(
        usuario=request.user
    ).first()

    if aprendiz is None:
        return HttpResponseForbidden(
            'Sua conta nÃ£o estÃ¡ vinculada a um aprendiz.'
        )

    if request.method == 'POST':
        form = EscalaForm(request.POST)

        if form.is_valid():
            data = form.cleaned_data['data']

            if data < timezone.localdate():
                form.add_error(
                    'data',
                    'NÃ£o Ã© possÃ­vel cadastrar uma escala em data passada.'
                )
            else:
                escala = form.save(commit=False)
                escala.aprendiz = aprendiz

                try:
                    with transaction.atomic():
                        escala.save()

                    messages.success(
                        request,
                        'HorÃ¡rio cadastrado com sucesso!'
                    )
                    return redirect('atividades:painel_atividades')

                except IntegrityError:
                    form.add_error(
                        'data',
                        'VocÃª jÃ¡ possui uma escala cadastrada nessa data.'
                    )
    else:
        form = EscalaForm()

    return render(request, 'catalogo/escala_form.html', {
        'form': form,
        'titulo': 'Cadastrar horÃ¡rio',
        'botao': 'Salvar horÃ¡rio',
    })


@login_required
def editar_escala(request, escala_id):
    aprendiz = Aprendiz.objects.filter(
        usuario=request.user
    ).first()

    if aprendiz is None:
        return HttpResponseForbidden(
            'Sua conta nÃ£o estÃ¡ vinculada a um aprendiz.'
        )

    escala = get_object_or_404(
        Escala,
        pk=escala_id,
        aprendiz=aprendiz
    )

    if escala.data <= timezone.localdate():
        messages.error(
            request,
            'Somente escalas de datas futuras podem ser alteradas.'
        )
        return redirect('atividades:painel_atividades')

    if jornada_registrada_na_data(aprendiz, escala.data):
        messages.error(
            request,
            'Esta escala possui registro de jornada e nÃ£o pode ser alterada.'
        )
        return redirect('atividades:painel_atividades')

    if request.method == 'POST':
        form = EscalaForm(request.POST, instance=escala)

        if form.is_valid():
            nova_data = form.cleaned_data['data']

            if nova_data <= timezone.localdate():
                form.add_error(
                    'data',
                    'A escala editada precisa ser de uma data futura.'
                )
            elif jornada_registrada_na_data(aprendiz, nova_data):
                form.add_error(
                    'data',
                    'JÃ¡ existe uma jornada registrada nessa data.'
                )
            else:
                try:
                    with transaction.atomic():
                        form.save()

                    messages.success(
                        request,
                        'Escala atualizada com sucesso!'
                    )
                    return redirect('atividades:painel_atividades')

                except IntegrityError:
                    form.add_error(
                        'data',
                        'VocÃª jÃ¡ possui uma escala cadastrada nessa data.'
                    )
    else:
        form = EscalaForm(instance=escala)

    return render(request, 'catalogo/escala_form.html', {
        'form': form,
        'escala': escala,
        'titulo': 'Editar horÃ¡rio',
        'botao': 'Salvar alteraÃ§Ãµes',
    })


@login_required
@require_POST
def excluir_escala(request, escala_id):
    aprendiz = Aprendiz.objects.filter(
        usuario=request.user
    ).first()

    if aprendiz is None:
        return HttpResponseForbidden(
            'Sua conta nÃ£o estÃ¡ vinculada a um aprendiz.'
        )

    escala = get_object_or_404(
        Escala,
        pk=escala_id,
        aprendiz=aprendiz
    )

    if escala.data <= timezone.localdate():
        messages.error(
            request,
            'Somente escalas de datas futuras podem ser excluÃ­das.'
        )
    elif jornada_registrada_na_data(aprendiz, escala.data):
        messages.error(
            request,
            'Esta escala possui registro de jornada e nÃ£o pode ser excluÃ­da.'
        )
    else:
        escala.delete()
        messages.success(
            request,
            'Escala excluÃ­da com sucesso!'
        )

    return redirect('atividades:painel_atividades')


@login_required
@require_POST
def movimentar_estoque(request):
    aprendiz = Aprendiz.objects.filter(
        usuario=request.user
    ).select_related('filial').first()

    if aprendiz is None:
        return HttpResponseForbidden(
            'Sua conta n?o est? vinculada a um aprendiz.'
        )

    formulario = MovimentacaoEstoqueForm(
        request.POST,
        filial=aprendiz.filial
    )

    if formulario.is_valid():
        dados = formulario.cleaned_data

        try:
            MovimentacaoEstoque.registrar(
                produto=dados['produto'],
                tipo=dados['tipo'],
                quantidade=dados['quantidade'],
                responsavel=request.user,
                observacao=dados['observacao']
            )
            messages.success(
                request,
                'Movimenta??o de estoque registrada com sucesso!'
            )
        except ValidationError as erro:
            messages.error(request, ' '.join(erro.messages))
    else:
        messages.error(
            request,
            'N?o foi poss?vel registrar. Confira os dados informados.'
        )

    return redirect('catalogo:produtos')



# =====================================================
# CANDIDATURAS
# =====================================================

def enviar_curriculo(request, filial_id):
    filial = get_object_or_404(Filial, pk=filial_id)

    if request.method == 'POST':
        formulario = CandidaturaForm(
            request.POST,
            request.FILES
        )

        if formulario.is_valid():
            candidatura = formulario.save(commit=False)
            candidatura.filial = filial
            candidatura.save()

            messages.success(
                request,
                'Currículo enviado com sucesso!'
            )

            return redirect(
                'catalogo:candidatura_enviar',
                filial_id=filial.pk
            )
    else:
        formulario = CandidaturaForm()

    return render(
        request,
        'catalogo/candidatura_form.html',
        {
            'formulario': formulario,
            'filial': filial,
        }
    )


@user_passes_test(
    lambda usuario: usuario.is_active and usuario.is_staff
)
def baixar_curriculo(request, candidatura_id):
    candidatura = get_object_or_404(
        Candidatura,
        pk=candidatura_id
    )

    try:
        arquivo = candidatura.curriculo.open('rb')
        return FileResponse(
            arquivo,
            as_attachment=True,
            filename=f'curriculo_{candidatura.pk}.pdf',
            content_type='application/pdf'
        )
    except (FileNotFoundError, OSError):
        messages.error(
            request,
            'O arquivo deste currículo não foi encontrado.'
        )
        return redirect('admin:catalogo_candidatura_changelist')
