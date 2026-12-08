from django import forms
from catalogo.models import Ocorrencia, Solicitacao


class OcorrenciaForm(forms.ModelForm):

    class Meta:
        model = Ocorrencia
        fields = ('titulo', 'descricao')


class SolicitacaoForm(forms.ModelForm):

    class Meta:
        model = Solicitacao
        fields = ('tipo', 'titulo', 'descricao')