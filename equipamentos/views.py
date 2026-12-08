
import secrets
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import (
    authenticate,
    login as auth_login,
    logout as auth_logout,
)
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import (
    Categoria,
    Equipamento,
    Kit,
    ItemKit,
    Atividade,
    Etapa,
    AutorizacaoAcesso,
    Perfil,
    CodigoVerificacao,
    SolicitacaoProfessor,
)

from .forms import (
    CategoriaForm,
    EquipamentoForm,
    KitForm,
    ItemKitForm,
    AtividadeForm,
    EtapaForm,
)

from .permissoes import catalogo_required

# PÁGINAS INICIAIS

ITENS_POR_PAGINA = 9


def dashboard(request):
    return render(request, 'HTML/BASE/dashboard.html')


@require_POST
def logout_view(request):
    auth_logout(request)
    messages.success(request, 'Você saiu da sua conta.')
    return redirect('login')

# LOGIN
def login(request):
    erro = None

    if request.method == 'POST':
        if 'matricula_aluno' in request.POST:
            matricula = request.POST.get('matricula_aluno', '').strip()
            senha = request.POST.get('senha_aluno', '')
            tipo_esperado = 'aluno'

        elif 'matricula_professor' in request.POST:
            matricula = request.POST.get('matricula_professor', '').strip()
            senha = request.POST.get('senha_professor', '')
            tipo_esperado = 'professor'

        else:
            matricula = ''
            senha = ''
            tipo_esperado = None

        usuario = authenticate(
            request,
            username=matricula,
            password=senha
        )

        if usuario is not None:
            try:
                perfil = usuario.perfil
            except Perfil.DoesNotExist:
                perfil = None

            if usuario.is_staff:
                auth_login(request, usuario)
                return redirect('painel_administrativo')

            if perfil and perfil.tipo_usuario == tipo_esperado:
                auth_login(request, usuario)

                if perfil.tipo_usuario == 'professor':
                    return redirect('configuracoes_professor')

                if perfil.tipo_usuario == 'aluno':
                    return redirect('painel_aluno')

                return redirect('inicio')

        erro = 'Matrícula ou senha inválida.'

    return render(
        request,
        'HTML/BASE/login.html',
        {'erro': erro}
    )

# ÁREA DO ALUNO

def painel_aluno(request):
    if not request.user.is_authenticated:
        return redirect('login')

    try:
        perfil = request.user.perfil
    except Perfil.DoesNotExist:
        messages.error(request, 'Perfil de aluno não encontrado.')
        return redirect('login')

    if perfil.tipo_usuario != 'aluno':
        messages.error(request, 'Esta área é exclusiva para estudantes.')
        return redirect('inicio')

    return render(
        request,
        'aluno/painel_aluno.html',
        {'perfil': perfil}
    )

# ÁREA DO ALUNO - ATIVIDADES

def atividades_aluno(request):
    if not request.user.is_authenticated:
        return redirect('login')

    if not hasattr(request.user, 'perfil') or request.user.perfil.tipo_usuario != 'aluno':
        return redirect('inicio')

    atividades = Atividade.objects.select_related('kit').all()

    return render(
        request,
        'aluno/atividades_aluno.html',
        {'atividades': atividades}
    )


def detalhes_atividade_aluno(request, id):
    if not request.user.is_authenticated:
        return redirect('login')

    if not hasattr(request.user, 'perfil') or request.user.perfil.tipo_usuario != 'aluno':
        return redirect('inicio')

    atividade = get_object_or_404(
        Atividade.objects.select_related('kit').prefetch_related('etapas'),
        id=id
    )

    return render(
        request,
        'aluno/detalhes_atividade_aluno.html',
        {'atividade': atividade}
    )

# ADMINISTRAÇÃO
def login_administrador(request):
    erro = None

    if request.user.is_authenticated and request.user.is_staff:
        return redirect('painel_administrativo')

    if request.method == 'POST':
        matricula = request.POST.get('matricula_admin', '').strip()
        senha = request.POST.get('senha_admin', '')

        usuario = authenticate(
            request,
            username=matricula,
            password=senha
        )

        if usuario is not None and usuario.is_staff:
            auth_login(request, usuario)
            return redirect('painel_administrativo')

        erro = (
            'Matrícula ou senha inválida, ou usuário sem '
            'permissão de administrador.'
        )

    return render(
        request,
        'administração/login_administrador.html',
        {'erro': erro}
    )


def _verificar_administrador(request):
    if not request.user.is_authenticated:
        return redirect('login_administrador')

    if not request.user.is_staff:
        messages.error(
            request,
            'Você não tem permissão para acessar essa área.'
        )
        return redirect('inicio')

    return None


def painel_administrativo(request):
    resposta = _verificar_administrador(request)

    if resposta:
        return resposta

    solicitacoes_pendentes = SolicitacaoProfessor.objects.filter(
        status=SolicitacaoProfessor.PENDENTE
    ).count()

    contexto = {
        'solicitacoes_pendentes': solicitacoes_pendentes,
    }

    return render(
        request,
        'administração/painel_administrativo.html',
        contexto
    )

# CADASTRO DE ALUNO

MAX_TENTATIVAS_CODIGO = 5


def cadastro_aluno(request):
    erro = None
    sucesso = None
    verificacao_pendente = False
    dados = {}

    if request.method == 'POST':
        matricula = request.POST.get('matricula', '').strip()
        nome = request.POST.get('nome', '').strip()
        email = request.POST.get('email', '').strip().lower()
        semestre = request.POST.get('semestre', '').strip()
        senha = request.POST.get('senha', '')
        confirmar_senha = request.POST.get('confirmar_senha', '')
        codigo = request.POST.get('codigo_verificacao', '').strip()

        etapa_confirmacao = request.POST.get('codigo_enviado') == '1'
        verificacao_pendente = etapa_confirmacao

        dados = {
            'matricula': matricula,
            'nome': nome,
            'email': email,
            'semestre': semestre,
        }

        if not all([matricula, nome, email, semestre, senha, confirmar_senha]):
            erro = 'Preencha todos os campos.'

        elif semestre not in ['1', '2', '3', '4', '5']:
            erro = 'Selecione um semestre válido.'

        elif senha != confirmar_senha:
            erro = 'As senhas informadas não são iguais.'

        elif len(senha) < 8:
            erro = 'A senha deve possuir pelo menos 8 caracteres.'

        else:
            autorizacao = AutorizacaoAcesso.objects.filter(
                matricula=matricula,
                email__iexact=email,
                tipo_usuario=AutorizacaoAcesso.ALUNO,
                autorizado=True
            ).first()

            if not autorizacao:
                erro = (
                    'Matrícula e e-mail não encontrados na lista de alunos '
                    'autorizados. Confira os dados ou procure o responsável.'
                )

            elif autorizacao.situacao not in [
                AutorizacaoAcesso.CURSANDO,
                AutorizacaoAcesso.CONCLUIDA
            ]:
                erro = (
                    'Seu cadastro ainda não está liberado. '
                    'É necessário estar cursando ou já ter cursado '
                    'Redes de Computadores.'
                )

            elif User.objects.filter(username=matricula).exists():
                erro = 'Já existe uma conta cadastrada com essa matrícula.'

            elif not etapa_confirmacao:
                codigo_gerado = f'{secrets.randbelow(1000000):06d}'

                CodigoVerificacao.objects.filter(
                    matricula=matricula,
                    email=email,
                    usado=False
                ).update(usado=True)

                verificacao = CodigoVerificacao.objects.create(
                    matricula=matricula,
                    email=email,
                    codigo_hash=make_password(codigo_gerado),
                    expira_em=timezone.now() + timedelta(minutes=10)
                )

                try:
                    send_mail(
                        subject='Código de verificação - KitRedes',
                        message=(
                            f'Olá, {nome}!\n\n'
                            f'Seu código de verificação é: {codigo_gerado}\n\n'
                            'Esse código é válido por 10 minutos.'
                        ),
                        from_email=None,
                        recipient_list=[email],
                        fail_silently=False,
                    )

                    verificacao_pendente = True
                    sucesso = (
                        'Código gerado! Confira o terminal do Django '
                        'para visualizar o código de verificação.'
                    )

                except Exception:
                    verificacao.delete()
                    erro = (
                        'Não foi possível gerar o envio do código. '
                        'Tente novamente.'
                    )

            else:
                if not codigo:
                    erro = 'Informe o código de verificação.'

                else:
                    verificacao = CodigoVerificacao.objects.filter(
                        matricula=matricula,
                        email=email,
                        usado=False
                    ).order_by('-criado_em').first()

                    if not verificacao:
                        erro = (
                            'Nenhum código válido foi encontrado. '
                            'Solicite um novo código.'
                        )
                        verificacao_pendente = False

                    elif verificacao.expira_em < timezone.now():
                        verificacao.usado = True
                        verificacao.save(update_fields=['usado'])

                        erro = 'O código expirou. Solicite um novo código.'
                        verificacao_pendente = False

                    elif not check_password(
                        codigo,
                        verificacao.codigo_hash
                    ):
                        verificacao.tentativas += 1

                        if verificacao.tentativas >= MAX_TENTATIVAS_CODIGO:
                            verificacao.usado = True
                            erro = (
                                'Muitas tentativas incorretas. '
                                'Solicite um novo código.'
                            )
                            verificacao_pendente = False
                        else:
                            erro = 'Código de verificação incorreto.'
                            verificacao_pendente = True

                        verificacao.save(update_fields=['tentativas', 'usado'])

                    else:
                        try:
                            with transaction.atomic():
                                if User.objects.filter(
                                    username=matricula
                                ).exists():
                                    raise ValueError(
                                        'Já existe uma conta cadastrada '
                                        'com essa matrícula.'
                                    )

                                usuario = User.objects.create_user(
                                    username=matricula,
                                    email=email,
                                    password=senha,
                                    first_name=nome
                                )

                                Perfil.objects.create(
                                    usuario=usuario,
                                    matricula=matricula,
                                    tipo_usuario=AutorizacaoAcesso.ALUNO,
                                    semestre=int(semestre)
                                )

                                verificacao.usado = True
                                verificacao.save(update_fields=['usado'])

                            auth_login(request, usuario)
                            return redirect('inicio')

                        except (IntegrityError, ValueError):
                            erro = (
                                'Não foi possível concluir o cadastro. '
                                'Verifique se essa matrícula já possui uma conta.'
                            )
                            verificacao_pendente = True

    return render(
        request,
        'aluno/cadastro_aluno.html',
        {
            'erro': erro,
            'sucesso': sucesso,
            'verificacao_pendente': verificacao_pendente,
            'dados': dados,
        }
    )


# CADASTRO DE PROFESSOR

def cadastro_professor(request):
    erro = None
    sucesso = None
    dados = {}

    if request.method == 'POST':
        matricula = request.POST.get('matricula', '').strip()
        nome = request.POST.get('nome', '').strip()
        email = request.POST.get('email', '').strip().lower()
        disciplina = request.POST.get('disciplina', '').strip()

        dados = {
            'matricula': matricula,
            'nome': nome,
            'email': email,
            'disciplina': disciplina,
        }

        if not all([matricula, nome, email, disciplina]):
            erro = 'Preencha todos os campos.'

        elif User.objects.filter(username=matricula).exists():
            erro = 'Já existe uma conta cadastrada com essa matrícula.'

        elif User.objects.filter(email__iexact=email).exists():
            erro = 'Já existe uma conta cadastrada com esse e-mail.'

        elif (
            AutorizacaoAcesso.objects.filter(matricula=matricula).exists()
            and not AutorizacaoAcesso.objects.filter(
                matricula=matricula,
                email__iexact=email,
                tipo_usuario=AutorizacaoAcesso.PROFESSOR
            ).exists()
        ):
            erro = 'Essa matrícula já está vinculada a outro cadastro.'

        elif (
            AutorizacaoAcesso.objects.filter(email__iexact=email).exists()
            and not AutorizacaoAcesso.objects.filter(
                matricula=matricula,
                email__iexact=email,
                tipo_usuario=AutorizacaoAcesso.PROFESSOR
            ).exists()
        ):
            erro = 'Esse e-mail já está vinculado a outro cadastro.'

        else:
            solicitacao_existente = SolicitacaoProfessor.objects.filter(
                matricula=matricula,
                email__iexact=email
            ).order_by('-criado_em').first()

            if (
                solicitacao_existente
                and solicitacao_existente.status == SolicitacaoProfessor.PENDENTE
            ):
                erro = 'Já existe uma solicitação aguardando análise.'

            elif (
                solicitacao_existente
                and solicitacao_existente.status == SolicitacaoProfessor.APROVADA
            ):
                sucesso = (
                    'Sua solicitação já foi aprovada! '
                    'Agora você pode criar sua conta.'
                )

            else:
                SolicitacaoProfessor.objects.create(
                    matricula=matricula,
                    nome=nome,
                    email=email,
                    disciplina=disciplina,
                    status=SolicitacaoProfessor.PENDENTE
                )

                sucesso = (
                    'Solicitação enviada com sucesso! '
                    'Aguarde a aprovação do administrador para criar sua conta.'
                )

    return render(
        request,
        'professor/cadastro_professor.html',
        {
            'erro': erro,
            'sucesso': sucesso,
            'dados': dados,
        }
    )


def finalizar_cadastro_professor(request):
    erro = None

    if request.method == 'POST':
        matricula = request.POST.get('matricula', '').strip()
        email = request.POST.get('email', '').strip().lower()
        senha = request.POST.get('senha', '')
        confirmar_senha = request.POST.get('confirmar_senha', '')

        solicitacao = SolicitacaoProfessor.objects.filter(
            matricula=matricula,
            email__iexact=email,
            status=SolicitacaoProfessor.APROVADA
        ).order_by('-criado_em').first()

        autorizacao = AutorizacaoAcesso.objects.filter(
            matricula=matricula,
            email__iexact=email,
            tipo_usuario=AutorizacaoAcesso.PROFESSOR,
            autorizado=True
        ).first()

        if not all([matricula, email, senha, confirmar_senha]):
            erro = 'Preencha todos os campos.'

        elif not solicitacao or not autorizacao:
            erro = (
                'Não encontramos uma solicitação aprovada '
                'com esses dados.'
            )

        elif senha != confirmar_senha:
            erro = 'As senhas informadas não são iguais.'

        elif len(senha) < 8:
            erro = 'A senha deve possuir pelo menos 8 caracteres.'

        elif User.objects.filter(username=matricula).exists():
            erro = 'Já existe uma conta cadastrada com essa matrícula.'

        elif User.objects.filter(email__iexact=email).exists():
            erro = 'Já existe uma conta cadastrada com esse e-mail.'

        else:
            try:
                with transaction.atomic():
                    usuario = User.objects.create_user(
                        username=matricula,
                        email=email,
                        password=senha,
                        first_name=solicitacao.nome
                    )

                    Perfil.objects.create(
                        usuario=usuario,
                        matricula=matricula,
                        tipo_usuario=AutorizacaoAcesso.PROFESSOR,
                        disciplina=solicitacao.disciplina
                    )

                auth_login(request, usuario)
                return redirect('configuracoes_professor')

            except IntegrityError:
                erro = (
                    'Não foi possível concluir o cadastro. '
                    'Verifique se essa matrícula já possui uma conta.'
                )

    return render(
        request,
        'professor/cadastro_professor_conta.html',
        {'erro': erro}
    )

# GERENCIAMENTO DE PROFESSORES

@user_passes_test(
    lambda usuario: usuario.is_authenticated and usuario.is_staff,
    login_url='login'
)
def solicitacoes_professores(request):
    resposta = _verificar_administrador(request)

    if resposta:
        return resposta

    solicitacoes = SolicitacaoProfessor.objects.all().order_by(
        '-criado_em'
    )

    return render(
        request,
        'professor/solicitacoes_professores.html',
        {'solicitacoes': solicitacoes}
    )


@require_POST
@user_passes_test(
    lambda usuario: usuario.is_authenticated and usuario.is_staff,
    login_url='login'
)
def aprovar_solicitacao_professor(request, id):
    resposta = _verificar_administrador(request)

    if resposta:
        return resposta

    solicitacao = get_object_or_404(
        SolicitacaoProfessor,
        id=id
    )

    if solicitacao.status != SolicitacaoProfessor.PENDENTE:
        messages.warning(request, 'Essa solicitação já foi analisada.')
        return redirect('solicitacoes_professores')

    try:
        with transaction.atomic():
            por_matricula = AutorizacaoAcesso.objects.filter(
                matricula=solicitacao.matricula
            ).first()

            por_email = AutorizacaoAcesso.objects.filter(
                email__iexact=solicitacao.email
            ).first()

            if por_matricula and por_email and por_matricula.pk != por_email.pk:
                raise ValueError(
                    'Matrícula e e-mail já pertencem a cadastros diferentes.'
                )

            autorizacao = por_matricula or por_email

            if autorizacao:
                if (
                    autorizacao.matricula != solicitacao.matricula
                    or autorizacao.email.lower() != solicitacao.email.lower()
                    or autorizacao.tipo_usuario != AutorizacaoAcesso.PROFESSOR
                ):
                    raise ValueError(
                        'A matrícula ou o e-mail já está vinculado a outro usuário.'
                    )

                autorizacao.autorizado = True
                autorizacao.save(update_fields=['autorizado'])

            else:
                AutorizacaoAcesso.objects.create(
                    matricula=solicitacao.matricula,
                    email=solicitacao.email,
                    tipo_usuario=AutorizacaoAcesso.PROFESSOR,
                    situacao=AutorizacaoAcesso.NAO_CURSOU,
                    autorizado=True
                )

            solicitacao.status = SolicitacaoProfessor.APROVADA
            solicitacao.save(update_fields=['status'])

        messages.success(
            request,
            f'A solicitação de {solicitacao.nome} foi aprovada.'
        )

    except (IntegrityError, ValueError) as erro:
        messages.error(request, str(erro))

    return redirect('solicitacoes_professores')


@require_POST
@user_passes_test(
    lambda usuario: usuario.is_authenticated and usuario.is_staff,
    login_url='login'
)
def recusar_solicitacao_professor(request, id):
    resposta = _verificar_administrador(request)

    if resposta:
        return resposta

    solicitacao = get_object_or_404(
        SolicitacaoProfessor,
        id=id
    )

    if solicitacao.status != SolicitacaoProfessor.PENDENTE:
        messages.warning(request, 'Essa solicitação já foi analisada.')

    else:
        solicitacao.status = SolicitacaoProfessor.RECUSADA
        solicitacao.save(update_fields=['status'])

        messages.success(
            request,
            f'A solicitação de {solicitacao.nome} foi recusada.'
        )

    return redirect('solicitacoes_professores')

# CRUD DE CATEGORIA

@login_required(login_url='login')
def lista_categorias(request):
    categorias = Categoria.objects.order_by('nome')

    busca = request.GET.get('q', '').strip()
    if busca:
        categorias = categorias.filter(
            Q(nome__icontains=busca) | Q(descricao__icontains=busca)
        )

    categorias_pagina = Paginator(categorias, ITENS_POR_PAGINA).get_page(
        request.GET.get('page')
    )

    return render(
        request,
        'equipamentos/categorias/lista.html',
        {'categorias': categorias_pagina, 'busca': busca}
    )


@catalogo_required
def nova_categoria(request):
    if request.method == 'POST':
        form = CategoriaForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('lista_categorias')

    else:
        form = CategoriaForm()

    return render(
        request,
        'equipamentos/categorias/formulario.html',
        {
            'form': form,
            'titulo': 'Adicionar categoria'
        }
    )


@login_required(login_url='login')
def detalhes_categoria(request, id):
    categoria = get_object_or_404(Categoria, id=id)

    return render(
        request,
        'equipamentos/categorias/detalhes.html',
        {'categoria': categoria}
    )


@catalogo_required
def editar_categoria(request, id):
    categoria = get_object_or_404(Categoria, id=id)

    if request.method == 'POST':
        form = CategoriaForm(request.POST, instance=categoria)

        if form.is_valid():
            form.save()
            return redirect('detalhes_categoria', id=categoria.id)

    else:
        form = CategoriaForm(instance=categoria)

    return render(
        request,
        'equipamentos/categorias/formulario.html',
        {
            'form': form,
            'titulo': 'Editar categoria'
        }
    )


@catalogo_required
def excluir_categoria(request, id):
    categoria = get_object_or_404(Categoria, id=id)

    if request.method == 'POST':
        categoria.delete()
        return redirect('lista_categorias')

    return render(
        request,
        'equipamentos/categorias/excluir.html',
        {'categoria': categoria}
    )

# CRUD DE EQUIPAMENTO

@login_required(login_url='login')
def lista_equipamentos(request):
    equipamentos = Equipamento.objects.select_related('categoria').order_by('nome')

    busca = request.GET.get('q', '').strip()
    categoria_id = request.GET.get('categoria', '').strip()

    if busca:
        equipamentos = equipamentos.filter(
            Q(nome__icontains=busca) | Q(descricao__icontains=busca)
        )

    if categoria_id:
        equipamentos = equipamentos.filter(categoria_id=categoria_id)

    equipamentos_pagina = Paginator(
        equipamentos, ITENS_POR_PAGINA
    ).get_page(request.GET.get('page'))

    return render(
        request,
        'HTML/BASE/lista.html',
        {
            'equipamentos': equipamentos_pagina,
            'categorias': Categoria.objects.order_by('nome'),
            'busca': busca,
            'categoria_selecionada': categoria_id,
        }
    )


@catalogo_required
def novo_equipamento(request):
    if request.method == 'POST':
        form = EquipamentoForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            return redirect('lista_equipamentos')

    else:
        form = EquipamentoForm()

    return render(
        request,
        'HTML/BASE/formulario.html',
        {
            'form': form,
            'titulo': 'Adicionar equipamento'
        }
    )


@login_required(login_url='login')
def detalhes_equipamento(request, id):
    equipamento = get_object_or_404(Equipamento, id=id)

    return render(
        request,
        'HTML/BASE/detalhes.html',
        {'equipamento': equipamento}
    )


@catalogo_required
def editar_equipamento(request, id):
    equipamento = get_object_or_404(Equipamento, id=id)

    if request.method == 'POST':
        form = EquipamentoForm(
            request.POST,
            request.FILES,
            instance=equipamento
        )

        if form.is_valid():
            form.save()
            return redirect('detalhes_equipamento', id=equipamento.id)

    else:
        form = EquipamentoForm(instance=equipamento)

    return render(
        request,
        'HTML/BASE/formulario.html',
        {
            'form': form,
            'titulo': 'Editar equipamento'
        }
    )


@catalogo_required
def excluir_equipamento(request, id):
    equipamento = get_object_or_404(Equipamento, id=id)

    if request.method == 'POST':
        equipamento.delete()
        return redirect('lista_equipamentos')

    return render(
        request,
        'HTML/BASE/excluir.html',
        {'equipamento': equipamento}
    )

# CRUD DE KIT

@login_required(login_url='login')
def lista_kits(request):
    kits = Kit.objects.order_by('nome')

    busca = request.GET.get('q', '').strip()
    if busca:
        kits = kits.filter(
            Q(nome__icontains=busca) | Q(descricao__icontains=busca)
        )

    kits_pagina = Paginator(kits, ITENS_POR_PAGINA).get_page(
        request.GET.get('page')
    )

    return render(
        request,
        'equipamentos/kits/lista.html',
        {'kits': kits_pagina, 'busca': busca}
    )


@catalogo_required
def novo_kit(request):
    if request.method == 'POST':
        form = KitForm(request.POST, request.FILES)

        if form.is_valid():
            composicao = processar_composicao_kit(request, form)

            if composicao is not None:
                with transaction.atomic():
                    kit = form.save()

                    for equipamento, quantidade in composicao:
                        ItemKit.objects.update_or_create(
                            kit=kit,
                            equipamento=equipamento,
                            defaults={'quantidade': quantidade}
                        )

                messages.success(request, 'Kit cadastrado com sucesso!')
                return redirect('detalhes_kit', id=kit.id)

    else:
        form = KitForm()

    contexto = contexto_formulario_kit(
        form,
        'Adicionar kit',
        request=request
    )

    return render(
        request,
        'equipamentos/kits/formulario.html',
        contexto
    )


@login_required(login_url='login')
def detalhes_kit(request, id):
    kit = get_object_or_404(
        Kit.objects.prefetch_related(
            'itens__equipamento',
            'itens__equipamento__categoria'
        ),
        id=id
    )

    return render(
        request,
        'equipamentos/kits/detalhes.html',
        {'kit': kit}
    )


@catalogo_required
def editar_kit(request, id):
    kit = get_object_or_404(Kit, id=id)

    if request.method == 'POST':
        form = KitForm(
            request.POST,
            request.FILES,
            instance=kit
        )

        if form.is_valid():
            composicao = processar_composicao_kit(request, form)

            if composicao is not None:
                with transaction.atomic():
                    kit = form.save()

                    ids_selecionados = [
                        equipamento.id
                        for equipamento, quantidade in composicao
                    ]

                    kit.itens.exclude(
                        equipamento_id__in=ids_selecionados
                    ).delete()

                    for equipamento, quantidade in composicao:
                        ItemKit.objects.update_or_create(
                            kit=kit,
                            equipamento=equipamento,
                            defaults={'quantidade': quantidade}
                        )

                messages.success(request, 'Kit atualizado com sucesso!')
                return redirect('detalhes_kit', id=kit.id)

    else:
        form = KitForm(instance=kit)

    contexto = contexto_formulario_kit(
        form,
        'Editar kit',
        kit=kit,
        request=request
    )

    return render(
        request,
        'equipamentos/kits/formulario.html',
        contexto
    )


@catalogo_required
def excluir_kit(request, id):
    kit = get_object_or_404(Kit, id=id)

    if request.method == 'POST':
        kit.delete()
        return redirect('lista_kits')

    return render(
        request,
        'equipamentos/kits/excluir.html',
        {'kit': kit}
    )

# GERENCIAMENTO DE ITENS DO KIT

@catalogo_required
def adicionar_item_kit(request, kit_id):
    kit = get_object_or_404(Kit, id=kit_id)

    if request.method == 'POST':
        form = ItemKitForm(request.POST)

        if form.is_valid():
            item = form.save(commit=False)
            item.kit = kit
            item.save()

            return redirect('detalhes_kit', id=kit.id)

    else:
        form = ItemKitForm()

    return render(
        request,
        'equipamentos/kits/item_formulario.html',
        {
            'form': form,
            'kit': kit,
            'titulo': 'Adicionar equipamento ao kit'
        }
    )


@catalogo_required
def editar_item_kit(request, id):
    item = get_object_or_404(ItemKit, id=id)

    if request.method == 'POST':
        form = ItemKitForm(request.POST, instance=item)

        if form.is_valid():
            form.save()
            return redirect('detalhes_kit', id=item.kit.id)

    else:
        form = ItemKitForm(instance=item)

    return render(
        request,
        'equipamentos/kits/item_formulario.html',
        {
            'form': form,
            'kit': item.kit,
            'titulo': 'Editar equipamento do kit'
        }
    )


@catalogo_required
def excluir_item_kit(request, id):
    item = get_object_or_404(ItemKit, id=id)
    kit_id = item.kit.id

    if request.method == 'POST':
        item.delete()
        return redirect('detalhes_kit', id=kit_id)

    return render(
        request,
        'equipamentos/kits/item_excluir.html',
        {'item': item}
    )

# CRUD DE ATIVIDADE

@login_required(login_url='login')
def lista_atividades(request):
    atividades = Atividade.objects.select_related('kit').order_by('titulo')

    busca = request.GET.get('q', '').strip()
    kit_id = request.GET.get('kit', '').strip()

    if busca:
        atividades = atividades.filter(
            Q(titulo__icontains=busca) |
            Q(objetivo__icontains=busca) |
            Q(descricao__icontains=busca)
        )

    if kit_id:
        atividades = atividades.filter(kit_id=kit_id)

    atividades_pagina = Paginator(
        atividades, ITENS_POR_PAGINA
    ).get_page(request.GET.get('page'))

    return render(
        request,
        'equipamentos/atividades/lista.html',
        {
            'atividades': atividades_pagina,
            'kits': Kit.objects.order_by('nome'),
            'busca': busca,
            'kit_selecionado': kit_id,
        }
    )


@catalogo_required
def nova_atividade(request):
    if request.method == 'POST':
        form = AtividadeForm(request.POST)

        if form.is_valid():
            atividade = form.save()

            messages.success(
                request,
                'Atividade cadastrada com sucesso!'
            )

            return redirect('detalhes_atividade', id=atividade.id)

    else:
        form = AtividadeForm()

    return render(
        request,
        'equipamentos/atividades/formulario.html',
        {
            'form': form,
            'titulo': 'Adicionar atividade'
        }
    )


@login_required(login_url='login')
def detalhes_atividade(request, id):
    atividade = get_object_or_404(
        Atividade.objects.select_related('kit').prefetch_related('etapas'),
        id=id
    )

    return render(
        request,
        'equipamentos/atividades/detalhes.html',
        {'atividade': atividade}
    )


@catalogo_required
def editar_atividade(request, id):
    atividade = get_object_or_404(Atividade, id=id)

    if request.method == 'POST':
        form = AtividadeForm(request.POST, instance=atividade)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Atividade atualizada com sucesso!'
            )

            return redirect('detalhes_atividade', id=atividade.id)

    else:
        form = AtividadeForm(instance=atividade)

    return render(
        request,
        'equipamentos/atividades/formulario.html',
        {
            'form': form,
            'titulo': 'Editar atividade'
        }
    )


@catalogo_required
def excluir_atividade(request, id):
    atividade = get_object_or_404(Atividade, id=id)

    if request.method == 'POST':
        atividade.delete()

        messages.success(
            request,
            'Atividade excluída com sucesso!'
        )

        return redirect('lista_atividades')

    return render(
        request,
        'equipamentos/atividades/excluir.html',
        {'atividade': atividade}
    )

# CRUD DE ETAPA

@login_required(login_url='login')
def lista_etapas(request):
    etapas = Etapa.objects.select_related('atividade').order_by('atividade__titulo', 'ordem')

    busca = request.GET.get('q', '').strip()
    if busca:
        etapas = etapas.filter(
            Q(titulo__icontains=busca) | Q(descricao__icontains=busca)
        )

    etapas_pagina = Paginator(etapas, ITENS_POR_PAGINA).get_page(
        request.GET.get('page')
    )

    return render(
        request,
        'equipamentos/etapas/lista.html',
        {'etapas': etapas_pagina, 'busca': busca}
    )


@catalogo_required
def nova_etapa(request):
    if request.method == 'POST':
        form = EtapaForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            return redirect('lista_etapas')

    else:
        form = EtapaForm()

    return render(
        request,
        'equipamentos/etapas/formulario.html',
        {
            'form': form,
            'titulo': 'Adicionar etapa'
        }
    )


@login_required(login_url='login')
def detalhes_etapa(request, id):
    etapa = get_object_or_404(Etapa, id=id)

    return render(
        request,
        'equipamentos/etapas/detalhes.html',
        {'etapa': etapa}
    )


@catalogo_required
def editar_etapa(request, id):
    etapa = get_object_or_404(Etapa, id=id)

    if request.method == 'POST':
        form = EtapaForm(
            request.POST,
            request.FILES,
            instance=etapa
        )

        if form.is_valid():
            form.save()
            return redirect('detalhes_etapa', id=etapa.id)

    else:
        form = EtapaForm(instance=etapa)

    return render(
        request,
        'equipamentos/etapas/formulario.html',
        {
            'form': form,
            'titulo': 'Editar etapa'
        }
    )


@catalogo_required
def excluir_etapa(request, id):
    etapa = get_object_or_404(Etapa, id=id)

    if request.method == 'POST':
        etapa.delete()
        return redirect('lista_etapas')

    return render(
        request,
        'equipamentos/etapas/excluir.html',
        {'etapa': etapa}
    )


# FUNÇÕES AUXILIARES DOS KITS

def contexto_formulario_kit(form, titulo, kit=None, request=None):
    composicao_atual = {}

    if kit:
        composicao_atual = {
            item.equipamento_id: item.quantidade
            for item in kit.itens.all()
        }

    selecionados = set()

    if request and request.method == 'POST':
        selecionados = set(request.POST.getlist('equipamentos'))
    else:
        selecionados = {str(id) for id in composicao_atual}

    categorias = Categoria.objects.prefetch_related(
        'equipamentos'
    ).all()

    categorias_com_equipamentos = []

    for categoria in categorias:
        equipamentos_categoria = []

        for equipamento in categoria.equipamentos.all():
            equipamento_id = str(equipamento.id)
            selecionado = equipamento_id in selecionados

            if request and request.method == 'POST':
                quantidade = request.POST.get(
                    f'quantidade_{equipamento.id}',
                    '1'
                )
            else:
                quantidade = composicao_atual.get(
                    equipamento.id,
                    1
                )

            equipamentos_categoria.append({
                'equipamento': equipamento,
                'selecionado': selecionado,
                'quantidade': quantidade,
            })

        categorias_com_equipamentos.append({
            'categoria': categoria,
            'equipamentos': equipamentos_categoria,
        })

    return {
        'form': form,
        'titulo': titulo,
        'categorias_com_equipamentos': categorias_com_equipamentos,
    }


def processar_composicao_kit(request, form):
    ids_recebidos = request.POST.getlist('equipamentos')

    try:
        ids = [int(valor) for valor in ids_recebidos]
    except (TypeError, ValueError):
        form.add_error(None, 'Seleção de equipamentos inválida.')
        return None

    if len(ids) != len(set(ids)):
        form.add_error(None, 'Há equipamentos repetidos na seleção.')
        return None

    equipamentos = list(
        Equipamento.objects.filter(id__in=ids)
    )

    if len(equipamentos) != len(ids):
        form.add_error(None, 'Um dos equipamentos selecionados não existe.')
        return None

    composicao = []

    for equipamento in equipamentos:
        valor = request.POST.get(
            f'quantidade_{equipamento.id}',
            '1'
        )

        try:
            quantidade = int(valor)
        except (TypeError, ValueError):
            form.add_error(
                None,
                f'Informe uma quantidade válida para {equipamento.nome}.'
            )
            return None

        if quantidade < 1:
            form.add_error(
                None,
                f'A quantidade de {equipamento.nome} deve ser maior que zero.'
            )
            return None

        composicao.append((equipamento, quantidade))

    return composicao


# CONFIGURAÇÕES DO PROFESSOR

@catalogo_required
def configuracoes_professor(request):
    return render(
        request,
        'professor/configuracoes_professor.html'
    )
