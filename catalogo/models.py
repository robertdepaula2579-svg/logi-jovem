
from django.db import models, transaction
from django.db.models import Q
from django.core.exceptions import ValidationError
from django.core.files.storage import FileSystemStorage
from django.conf import settings
from django.utils import timezone
from datetime import datetime, timedelta
import uuid


# =====================================================
# FILIAL
# =====================================================

class Filial(models.Model):



    nome = models.CharField(max_length=100)
    bairro = models.CharField(max_length=100)
    cidade = models.CharField(max_length=100)
    endereco = models.CharField(max_length=100)

    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        blank=True,
        null=True
    )

    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        blank=True,
        null=True
    )

    def __str__(self):
        return f'{self.nome} - {self.cidade}'


# =====================================================
# APRENDIZ
# =====================================================

class Aprendiz(models.Model):

    SETORES = [
        ('REPOSICAO', 'ReposiÃ§Ã£o'),
        ('ESTOQUE', 'Estoque'),
        ('CAIXA', 'Caixa'),
        ('FRENTE', 'Frente de loja'),
        ('ADMINISTRATIVO', 'Administrativo'),
        ('OUTRO', 'Outro'),
    ]

    SITUACOES = [
        ('ATIVO', 'Ativo'),
        ('AFASTADO', 'Afastado'),
        ('ENCERRADO', 'Contrato encerrado'),
    ]

    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='aprendiz'
    )

    nome = models.CharField(max_length=100)

    matricula = models.CharField(
        max_length=100,
        unique=True
    )

    telefone = models.CharField(max_length=20)

    filial = models.ForeignKey(
        Filial,
        on_delete=models.PROTECT,
        related_name='aprendizes'
    )

    setor = models.CharField(
        max_length=20,
        choices=SETORES,
        default='OUTRO'
    )

    funcao = models.CharField(
        max_length=100,
        default='Aprendiz'
    )

    situacao = models.CharField(
        max_length=15,
        choices=SITUACOES,
        default='ATIVO'
    )

    data_nascimento = models.DateField(
        null=True,
        blank=True
    )

    data_cadastro = models.DateTimeField(
        default=timezone.now
    )

    def __str__(self):
        return f'{self.nome} - {self.get_setor_display()}'

    class Meta:
        ordering = ['nome']
        verbose_name = 'Aprendiz'
        verbose_name_plural = 'Aprendizes'


# =====================================================
# CAT?LOGO DE ATIVIDADES POR SETOR
# =====================================================

class ModeloAtividade(models.Model):

    titulo = models.CharField(max_length=100)
    descricao = models.TextField()

    setor = models.CharField(
        max_length=20,
        choices=Aprendiz.SETORES
    )

    prazo_dias = models.PositiveIntegerField(default=7)
    ordem = models.PositiveIntegerField(default=0)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.titulo} - {self.get_setor_display()}'

    class Meta:
        ordering = ['setor', 'ordem', 'titulo']
        verbose_name = 'Modelo de atividade'
        verbose_name_plural = 'Cat?logo de atividades'


# =====================================================
# ATIVIDADES
# =====================================================

class Atividade(models.Model):

    titulo = models.CharField(max_length=100)
    descricao = models.TextField()
    data = models.DateField()

    concluida = models.BooleanField(default=False)

    data_conclusao = models.DateTimeField(
        null=True,
        blank=True
    )

    aprendiz = models.ForeignKey(
        Aprendiz,
        on_delete=models.CASCADE,
        related_name='atividades'
    )

    modelo = models.ForeignKey(
        'ModeloAtividade',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='atividades'
    )

    def __str__(self):
        return self.titulo

    def concluir(self):

        if self.concluida:
            raise ValidationError(
                'Esta atividade jÃ¡ foi concluÃ­da.'
            )

        self.concluida = True
        self.data_conclusao = timezone.now()

        self.save(
            update_fields=[
                'concluida',
                'data_conclusao'
            ]
        )


# =====================================================
# ORIENTAÃ‡Ã•ES
# =====================================================

class Orientacao(models.Model):

    SETORES = [
        ('REPOSICAO', 'ReposiÃ§Ã£o'),
        ('ESTOQUE', 'Estoque'),
        ('CAIXA', 'Caixa'),
        ('FRENTE', 'Frente de loja'),
        ('ADMINISTRATIVO', 'Administrativo'),
        ('GERAL', 'Geral'),
    ]

    titulo = models.CharField(max_length=150)

    setor = models.CharField(
        max_length=20,
        choices=SETORES,
        default='GERAL'
    )

    conteudo = models.TextField()

    ordem = models.PositiveIntegerField(default=0)

    ativo = models.BooleanField(default=True)

    data_criacao = models.DateTimeField(
        auto_now_add=True
    )

    data_atualizacao = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f'{self.titulo} - {self.get_setor_display()}'

    class Meta:
        ordering = ['setor', 'ordem', 'titulo']
        verbose_name = 'OrientaÃ§Ã£o'
        verbose_name_plural = 'OrientaÃ§Ãµes'


# =====================================================
# PRODUTOS
# =====================================================

class Produto(models.Model):

    filial = models.ForeignKey(
        Filial,
        on_delete=models.PROTECT,
        related_name='produtos'
    )



    nome = models.CharField(max_length=100)

    codigo_barras = models.CharField(max_length=50)

    descricao = models.TextField(blank=True)

    quantidade_estoque = models.PositiveIntegerField(
        default=0
    )

    preco = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    data_cadastro = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f'{self.nome} - {self.filial.nome}'

    def clean(self):
        super().clean()

        if self.preco is not None and self.preco < 0:
            raise ValidationError(
                'O preÃ§o nÃ£o pode ser negativo.'
            )

        if self.codigo_barras:
            self.codigo_barras = self.codigo_barras.strip()

            if not self.codigo_barras:
                raise ValidationError({
                    'codigo_barras':
                    'Informe um cÃ³digo de barras vÃ¡lido.'
                })

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['filial', 'codigo_barras'],
                name='produto_codigo_unico_por_filial'
            ),
            models.CheckConstraint(
                condition=models.Q(preco__gte=0),
                name='produto_preco_nao_negativo'
            ),
        ]

        ordering = ['nome']


# =====================================================
# MOVIMENTAÃ‡ÃƒO DE ESTOQUE
# =====================================================

class MovimentacaoEstoque(models.Model):

    TIPO_MOVIMENTACAO = [
        ('ENTRADA', 'Entrada'),
        ('SAIDA', 'SaÃ­da'),
    ]

    produto = models.ForeignKey(
        Produto,
        on_delete=models.PROTECT,
        related_name='movimentacoes'
    )

    responsavel = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='movimentacoes_estoque',
        blank=True,
        null=True

    )

    tipo = models.CharField(
        max_length=10,
        choices=TIPO_MOVIMENTACAO
    )

    quantidade = models.PositiveIntegerField()

    data_movimentacao = models.DateTimeField(
        auto_now_add=True
    )

    observacao = models.TextField(blank=True)

    def __str__(self):
        return f'{self.tipo} - {self.produto.nome}'

    @classmethod
    def registrar(
        cls,
        produto,
        tipo,
        quantidade,
        responsavel,
        observacao=''
    ):

        if quantidade <= 0:
            raise ValidationError(
                'A quantidade deve ser maior que zero.'
            )

        if tipo not in dict(cls.TIPO_MOVIMENTACAO):
            raise ValidationError(
                'Tipo de movimentaÃ§Ã£o invÃ¡lido.'
            )

        if not responsavel or not responsavel.is_authenticated:
            raise ValidationError(
                'Ã‰ necessÃ¡rio informar um usuÃ¡rio autenticado.'
            )

        aprendiz = Aprendiz.objects.filter(
            usuario=responsavel
        ).first()

        if aprendiz is None:
            raise ValidationError(
                'UsuÃ¡rio nÃ£o estÃ¡ vinculado a um aprendiz.'
            )

        with transaction.atomic():

            produto = Produto.objects.select_for_update().get(
                pk=produto.pk
            )

            if produto.filial_id != aprendiz.filial_id:
                raise ValidationError(
                    'VocÃª sÃ³ pode movimentar produtos da sua filial.'
                )

            if tipo == 'ENTRADA':
                produto.quantidade_estoque += quantidade

            elif tipo == 'SAIDA':

                if quantidade > produto.quantidade_estoque:
                    raise ValidationError(
                        'Estoque insuficiente para realizar esta saÃ­da.'
                    )

                produto.quantidade_estoque -= quantidade

            produto.save(
                update_fields=['quantidade_estoque']
            )

            movimentacao = cls.objects.create(
                produto=produto,
                responsavel=responsavel,
                tipo=tipo,
                quantidade=quantidade,
                observacao=observacao
            )

            return movimentacao

    class Meta:
        ordering = ['-data_movimentacao']


# =====================================================
# ESCALA
# =====================================================

class Escala(models.Model):

    aprendiz = models.ForeignKey(
        Aprendiz,
        on_delete=models.CASCADE,
        related_name='escalas'
    )

    data = models.DateField()

    horario_entrada = models.TimeField()

    horario_saida = models.TimeField()

    intervalo_minutos = models.PositiveIntegerField(
        default=60
    )

    observacao = models.TextField(blank=True)

    def __str__(self):
        return f'{self.aprendiz.nome} - {self.data}'

    def clean(self):
        super().clean()

        if (
            self.data
            and self.horario_entrada
            and self.horario_saida
        ):

            if self.horario_saida <= self.horario_entrada:
                raise ValidationError(
                    'O horÃ¡rio de saÃ­da deve ser posterior ao de entrada.'
                )

            entrada = datetime.combine(
                self.data,
                self.horario_entrada
            )

            saida = datetime.combine(
                self.data,
                self.horario_saida
            )

            duracao = saida - entrada

            if timedelta(minutes=self.intervalo_minutos) >= duracao:
                raise ValidationError(
                    'O intervalo deve ser menor que a duraÃ§Ã£o da jornada.'
                )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['aprendiz', 'data'],
                name='escala_unica_por_aprendiz_dia'
            )
        ]


# =====================================================
# OCORRÃŠNCIAS
# =====================================================

class Ocorrencia(models.Model):

    CATEGORIA_OCORRENCIA = [
        ('ESTOQUE', 'Estoque'),
        ('PRECOS', 'PreÃ§os'),
        ('EQUIPAMENTO', 'Equipamentos'),
        ('ORGANIZACAO', 'OrganizaÃ§Ã£o'),
        ('SEGURANCA', 'SeguranÃ§a'),
        ('OUTRO', 'Outro'),
    ]

    STATUS_OCORRENCIA = [
        ('ABERTA', 'Aberta'),
        ('EM_ANALISE', 'Em anÃ¡lise'),
        ('RESOLVIDA', 'Resolvida'),
        ('CANCELADA', 'Cancelada'),
    ]

    titulo = models.CharField(max_length=150)

    descricao = models.TextField()

    categoria = models.CharField(
        max_length=20,
        choices=CATEGORIA_OCORRENCIA,
        default='OUTRO'
    )

    aprendiz = models.ForeignKey(
        Aprendiz,
        on_delete=models.CASCADE,
        related_name='ocorrencias'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_OCORRENCIA,
        default='ABERTA'
    )

    data_registro = models.DateTimeField(
        auto_now_add=True
    )

    data_atualizacao = models.DateTimeField(
        auto_now=True
    )

    resposta = models.TextField(blank=True)

    def __str__(self):
        return f'{self.titulo} - {self.aprendiz.nome}'

    @property
    def esta_pendente(self):
        return self.status in ['ABERTA', 'EM_ANALISE']

    class Meta:
        ordering = ['-data_registro']


# =====================================================
# SOLICITAÃ‡Ã•ES
# =====================================================

class Solicitacao(models.Model):

    TIPO_SOLICITACAO = [
        ('ESCALA', 'AlteraÃ§Ã£o de escala'),
        ('ORIENTACAO', 'OrientaÃ§Ã£o'),
        ('MATERIAL', 'Material'),
        ('SETOR', 'Problema no setor'),
        ('OUTRO', 'Outro'),
    ]

    STATUS_SOLICITACAO = [
        ('ABERTA', 'Aberta'),
        ('EM_ANALISE', 'Em anÃ¡lise'),
        ('APROVADA', 'Aprovada'),
        ('RECUSADA', 'Recusada'),
        ('CONCLUIDA', 'ConcluÃ­da'),
    ]

    titulo = models.CharField(max_length=150)

    descricao = models.TextField()

    tipo = models.CharField(
        max_length=20,
        choices=TIPO_SOLICITACAO,
        default='OUTRO'
    )

    aprendiz = models.ForeignKey(
        Aprendiz,
        on_delete=models.CASCADE,
        related_name='solicitacoes'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_SOLICITACAO,
        default='ABERTA'
    )

    resposta = models.TextField(blank=True)

    data_solicitacao = models.DateTimeField(
        auto_now_add=True
    )

    data_atualizacao = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f'{self.titulo} - {self.aprendiz.nome}'

    @property
    def esta_pendente(self):
        return self.status in ['ABERTA', 'EM_ANALISE']

    class Meta:
        ordering = ['-data_solicitacao']


# =====================================================
# AVISOS
# =====================================================

class Aviso(models.Model):

    CATEGORIA_AVISO = [
        ('GERAL', 'Geral'),
        ('ESCALA', 'Escala'),
        ('ESTOQUE', 'Estoque'),
        ('SEGURANCA', 'SeguranÃ§a'),
        ('OUTRO', 'Outro'),
    ]

    PRIORIDADE_AVISO = [
        ('NORMAL', 'Normal'),
        ('IMPORTANTE', 'Importante'),
        ('URGENTE', 'Urgente'),
    ]

    titulo = models.CharField(max_length=100)

    mensagem = models.TextField()

    filial = models.ForeignKey(
        Filial,
        on_delete=models.CASCADE,
        related_name='avisos'
    )

    categoria = models.CharField(
        max_length=20,
        choices=CATEGORIA_AVISO,
        default='GERAL'
    )

    prioridade = models.CharField(
        max_length=15,
        choices=PRIORIDADE_AVISO,
        default='NORMAL'
    )

    data_publicacao = models.DateTimeField(
        auto_now_add=True
    )

    data_validade = models.DateField(
        null=True,
        blank=True
    )

    ativo = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.titulo} - {self.filial.nome}'

    @property
    def esta_vencido(self):

        if self.data_validade is None:
            return False

        return self.data_validade < timezone.localdate()

    @property
    def esta_visivel(self):
        return self.ativo and not self.esta_vencido

    @property
    def exige_atencao(self):
        return self.prioridade in ['IMPORTANTE', 'URGENTE']

    class Meta:
        ordering = ['-data_publicacao']


# =====================================================
# JORNADA DO APRENDIZ
# =====================================================

class Jornada(models.Model):

    aprendiz = models.ForeignKey(
        Aprendiz,
        on_delete=models.CASCADE,
        related_name='jornadas'
    )

    inicio = models.DateTimeField()
    fim = models.DateTimeField(null=True, blank=True)

    observacao = models.TextField(blank=True)

    def __str__(self):
        return f'{self.aprendiz.nome} - {self.inicio:%d/%m/%Y}'

    def clean(self):
        super().clean()

        if self.inicio and self.fim and self.fim <= self.inicio:
            raise ValidationError(
                'O encerramento deve ser posterior ao inÃ­cio.'
            )

    class Meta:
        ordering = ['-inicio']
        constraints = [
            models.UniqueConstraint(
                fields=['aprendiz'],
                condition=Q(fim__isnull=True),
                name='uma_jornada_aberta_por_aprendiz'
            )
        ]


# =====================================================
# INTERVALOS DA JORNADA
# =====================================================

class PausaJornada(models.Model):

    jornada = models.ForeignKey(
        Jornada,
        on_delete=models.CASCADE,
        related_name='pausas'
    )

    inicio = models.DateTimeField()
    fim = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f'Intervalo - {self.jornada.aprendiz.nome}'

    def clean(self):
        super().clean()

        if self.inicio and self.inicio < self.jornada.inicio:
            raise ValidationError(
                'O intervalo nÃ£o pode comeÃ§ar antes da jornada.'
            )

        if self.fim and self.fim <= self.inicio:
            raise ValidationError(
                'O retorno deve ser posterior ao inÃ­cio do intervalo.'
            )

        if self.jornada.fim:
            if not self.fim or self.fim > self.jornada.fim:
                raise ValidationError(
                    'O intervalo deve terminar antes do encerramento.'
                )

    class Meta:
        ordering = ['inicio']
        constraints = [
            models.UniqueConstraint(
                fields=['jornada'],
                condition=Q(fim__isnull=True),
                name='uma_pausa_aberta_por_jornada'
            )
        ]


# =====================================================
# CANDIDATURAS E ENVIO DE CURRICULOS
# =====================================================

class PrivateCurriculoStorage(FileSystemStorage):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault('location', settings.PRIVATE_MEDIA_ROOT)
        super().__init__(*args, **kwargs)

    def deconstruct(self):
        return ('catalogo.models.PrivateCurriculoStorage', (), {})


def caminho_curriculo(instance, filename):
    return f'curriculos/{uuid.uuid4().hex}.pdf'


class Candidatura(models.Model):

    STATUS_CHOICES = [
        ('PENDENTE', 'Pendente'),
        ('EM_ANALISE', 'Em análise'),
        ('APROVADO', 'Aprovado'),
        ('RECUSADO', 'Recusado'),
    ]

    filial = models.ForeignKey(
        Filial,
        on_delete=models.PROTECT,
        related_name='candidaturas'
    )

    nome = models.CharField(max_length=150)
    telefone = models.CharField(max_length=20)
    email = models.EmailField()
    curriculo = models.FileField(upload_to=caminho_curriculo, storage=PrivateCurriculoStorage())
    mensagem = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDENTE'
    )

    data_envio = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-data_envio']
        verbose_name = 'Candidatura'
        verbose_name_plural = 'Candidaturas'

    def __str__(self):
        return f'{self.nome} - {self.filial.nome}'

