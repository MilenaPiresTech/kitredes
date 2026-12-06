from django.db import models
from django.contrib.auth.models import User


class Categoria(models.Model):
    nome = models.CharField(max_length=100)
    descricao = models.TextField(blank=True)

    def __str__(self):
        return self.nome

class Equipamento(models.Model):
    UNIDADE = 'UN'
    METRO = 'M'
    KIT = 'KIT'

    UNIDADES_MEDIDA = [
        (UNIDADE, 'Unidade'),
        (METRO, 'Metro'),
        (KIT, 'Kit'),
    ]

    nome = models.CharField(max_length=150)
    descricao = models.TextField(blank=True)
    quantidade = models.PositiveIntegerField(default=0)
    unidade_medida = models.CharField(
        max_length=10,
        choices=UNIDADES_MEDIDA,
        default=UNIDADE
    )
    imagem = models.ImageField(
        upload_to='equipamentos/',
        blank=True,
        null=True
    )
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.CASCADE,
        related_name='equipamentos'
    )
    atividades = models.ManyToManyField(
        'Atividade',
        related_name='equipamentos',
        blank=True
    )

    def __str__(self):
        return self.nome


class Kit(models.Model):
    nome = models.CharField(max_length=150)
    descricao = models.TextField(blank=True)
    imagem = models.ImageField(
        upload_to='kits/',
        blank=True,
        null=True
    )
    equipamentos = models.ManyToManyField(
        Equipamento,
        through='ItemKit',
        related_name='kits',
        blank=True
    )

    def __str__(self):
        return self.nome


class ItemKit(models.Model):
    kit = models.ForeignKey(
        Kit,
        on_delete=models.CASCADE,
        related_name='itens'
    )
    equipamento = models.ForeignKey(
        Equipamento,
        on_delete=models.CASCADE,
        related_name='itens_kit'
    )
    quantidade = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['kit', 'equipamento'],
                name='unique_kit_equipamento'
            )
        ]

    def __str__(self):
        return f'{self.kit.nome} - {self.equipamento.nome}'


class Atividade(models.Model):
    titulo = models.CharField(max_length=200)
    objetivo = models.TextField()
    descricao = models.TextField(blank=True)
    organizacao = models.CharField(max_length=200, blank=True)
    produto_esperado = models.TextField(blank=True)
    kit = models.ForeignKey(
        Kit,
        on_delete=models.CASCADE,
        related_name='atividades'
    )

    def __str__(self):
        return self.titulo


class Etapa(models.Model):
    titulo = models.CharField(max_length=200)
    descricao = models.TextField()
    ordem = models.PositiveIntegerField(default=1)
    imagem = models.ImageField(
        upload_to='etapas/',
        blank=True,
        null=True
    )
    atividade = models.ForeignKey(
        Atividade,
        on_delete=models.CASCADE,
        related_name='etapas'
    )

    class Meta:
        ordering = ['ordem']
        constraints = [
            models.UniqueConstraint(
                fields=['atividade', 'ordem'],
                name='unique_ordem_por_atividade'
            )
        ]


class AutorizacaoAcesso(models.Model):

    ALUNO = 'aluno'
    PROFESSOR = 'professor'

    TIPOS_USUARIO = [
        (ALUNO, 'Aluno'),
        (PROFESSOR, 'Professor'),
    ]

    CURSANDO = 'cursando'
    CONCLUIDA = 'concluida'
    NAO_CURSOU = 'nao_cursou'

    SITUACOES = [
        (CURSANDO, 'Cursando Redes de Computadores'),
        (CONCLUIDA, 'Já cursou Redes de Computadores'),
        (NAO_CURSOU, 'Ainda não cursou'),
    ]

    matricula = models.CharField(max_length=30, unique=True)
    email = models.EmailField(unique=True)
    tipo_usuario = models.CharField(
        max_length=15,
        choices=TIPOS_USUARIO
    )
    situacao = models.CharField(
        max_length=15,
        choices=SITUACOES,
        default=NAO_CURSOU
    )
    autorizado = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.matricula} - {self.get_tipo_usuario_display()}'


class Perfil(models.Model):

    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='perfil'
    )

    matricula = models.CharField(max_length=30, unique=True)

    tipo_usuario = models.CharField(
        max_length=15,
        choices=AutorizacaoAcesso.TIPOS_USUARIO
    )

    semestre = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    disciplina = models.CharField(
        max_length=150,
        blank=True
    )

    def __str__(self):
        return f'{self.usuario.username} - {self.tipo_usuario}'


class CodigoVerificacao(models.Model):

    matricula = models.CharField(max_length=30)
    email = models.EmailField()
    codigo_hash = models.CharField(max_length=128)
    criado_em = models.DateTimeField(auto_now_add=True)
    expira_em = models.DateTimeField()
    usado = models.BooleanField(default=False)
    tentativas = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f'Código de {self.matricula}'


class SolicitacaoProfessor(models.Model):

    PENDENTE = 'pendente'
    APROVADA = 'aprovada'
    RECUSADA = 'recusada'

    STATUS = [
        (PENDENTE, 'Pendente'),
        (APROVADA, 'Aprovada'),
        (RECUSADA, 'Recusada'),
    ]

    matricula = models.CharField(max_length=30)
    nome = models.CharField(max_length=150)
    email = models.EmailField()
    disciplina = models.CharField(max_length=150)

    status = models.CharField(
        max_length=15,
        choices=STATUS,
        default=PENDENTE
    )

    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.nome} - {self.get_status_display()}'