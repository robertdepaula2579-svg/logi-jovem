
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction

from catalogo.models import Aprendiz, Filial, Produto, MovimentacaoEstoque, Candidatura


class CadastroAprendizForm(UserCreationForm):
    nome = forms.CharField(label='Nome completo', max_length=100)
    email = forms.EmailField(label='E-mail')
    matricula = forms.CharField(label='MatrÃ­cula', max_length=100)
    telefone = forms.CharField(label='Telefone', max_length=20)

    filial = forms.ModelChoiceField(
        label='Filial',
        queryset=Filial.objects.all()
    )

    setor = forms.ChoiceField(
        label='Setor',
        choices=Aprendiz.SETORES
    )

    data_nascimento = forms.DateField(
        label='Data de nascimento',
        widget=forms.DateInput(attrs={'type': 'date'})
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

   
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['username'].label = 'Nome de usuÃ¡rio'
        self.fields['username'].help_text = (
            'Escolha um nome simples para entrar na plataforma.'
        )

        self.fields['password1'].label = 'Senha'
        self.fields['password1'].help_text = (
            'Use pelo menos 8 caracteres. NÃ£o precisa colocar '
            'sÃ­mbolos nem letras maiÃºsculas.'
        )

        self.fields['password2'].label = 'Confirmar senha'
        self.fields['password2'].help_text = (
            'Digite novamente a mesma senha.'
        )

        self.fields['username'].widget.attrs.update({
            'placeholder': 'Escolha seu nome de usuÃ¡rio'
        })
        self.fields['password1'].widget.attrs.update({
            'placeholder': 'Crie sua senha'
        })
        self.fields['password2'].widget.attrs.update({
            'placeholder': 'Repita sua senha'
        })



    def clean_matricula(self):
        matricula = self.cleaned_data['matricula'].strip()

        if Aprendiz.objects.filter(matricula=matricula).exists():
            raise forms.ValidationError(
                'Esta matr?cula j? est? cadastrada.'
            )

        return matricula

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.email = self.cleaned_data['email']

        if commit:
            with transaction.atomic():
                usuario.save()

                Aprendiz.objects.create(
                    usuario=usuario,
                    nome=self.cleaned_data['nome'],
                    matricula=self.cleaned_data['matricula'],
                    telefone=self.cleaned_data['telefone'],
                    filial=self.cleaned_data['filial'],
                    setor=self.cleaned_data['setor'],
                    data_nascimento=self.cleaned_data['data_nascimento'],
                )

        return usuario


class EscalaForm(forms.ModelForm):

    class Meta:
        from catalogo.models import Escala

        model = Escala
        fields = [
            'data',
            'horario_entrada',
            'horario_saida',
            'intervalo_minutos',
            'observacao',
        ]

        labels = {
            'data': 'Data do expediente',
            'horario_entrada': 'HorÃ¡rio de entrada',
            'horario_saida': 'HorÃ¡rio de saÃ­da',
            'intervalo_minutos': 'Intervalo (minutos)',
            'observacao': 'ObservaÃ§Ãµes',
        }

        widgets = {
            'data': forms.DateInput(attrs={'type': 'date'}),
            'horario_entrada': forms.TimeInput(
                attrs={'type': 'time'}
            ),
            'horario_saida': forms.TimeInput(
                attrs={'type': 'time'}
            ),
            'intervalo_minutos': forms.NumberInput(
                attrs={'min': 0, 'step': 5}
            ),
            'observacao': forms.Textarea(
                attrs={'rows': 3}
            ),
        }

    def clean(self):
        dados = super().clean()

        data = dados.get('data')
        entrada = dados.get('horario_entrada')
        saida = dados.get('horario_saida')
        intervalo = dados.get('intervalo_minutos')

        if data and entrada and saida and intervalo is not None:
            from datetime import datetime, timedelta

            inicio = datetime.combine(data, entrada)
            fim = datetime.combine(data, saida)

            if fim <= inicio:
                self.add_error(
                    'horario_saida',
                    'A saÃ­da deve ser posterior Ã  entrada.'
                )
            elif timedelta(minutes=intervalo) >= fim - inicio:
                self.add_error(
                    'intervalo_minutos',
                    'O intervalo deve ser menor que a jornada.'
                )

        return dados


class MovimentacaoEstoqueForm(forms.ModelForm):

    class Meta:
        model = MovimentacaoEstoque
        fields = [
            'produto',
            'tipo',
            'quantidade',
            'observacao',
        ]

        labels = {
            'produto': 'Produto',
            'tipo': 'Tipo de movimenta??o',
            'quantidade': 'Quantidade',
            'observacao': 'Observa??o',
        }

        widgets = {
            'quantidade': forms.NumberInput(
                attrs={'min': 1, 'step': 1}
            ),
            'observacao': forms.Textarea(
                attrs={'rows': 3}
            ),
        }

    def __init__(self, *args, filial=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['produto'].queryset = (
            Produto.objects.filter(filial=filial).order_by('nome')
            if filial is not None
            else Produto.objects.none()
        )

    def clean_quantidade(self):
        quantidade = self.cleaned_data['quantidade']

        if quantidade <= 0:
            raise forms.ValidationError(
                'A quantidade deve ser maior que zero.'
            )

        return quantidade



class CandidaturaForm(forms.ModelForm):

    class Meta:
        model = Candidatura
        fields = [
            'nome',
            'telefone',
            'email',
            'curriculo',
            'mensagem',
        ]

        labels = {
            'nome': 'Nome completo',
            'telefone': 'Telefone',
            'email': 'E-mail',
            'curriculo': 'Currículo em PDF',
            'mensagem': 'Mensagem (opcional)',
        }

        widgets = {
            'mensagem': forms.Textarea(attrs={'rows': 4}),
            'curriculo': forms.ClearableFileInput(
                attrs={'accept': '.pdf,application/pdf'}
            ),
        }

    def clean_curriculo(self):
        arquivo = self.cleaned_data.get('curriculo')

        if not arquivo:
            raise forms.ValidationError('Envie seu currículo em PDF.')

        if not arquivo.name.lower().endswith('.pdf'):
            raise forms.ValidationError('Somente arquivos PDF são aceitos.')

        if arquivo.size > 5 * 1024 * 1024:
            raise forms.ValidationError('O currículo deve ter no máximo 5 MB.')

        inicio = arquivo.read(5)
        arquivo.seek(0)

        if inicio != b'%PDF-':
            raise forms.ValidationError(
                'O arquivo enviado não parece ser um PDF válido.'
            )

        return arquivo
