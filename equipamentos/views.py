import secrets
from datetime import timedelta

from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.db import transaction
from django.shortcuts import render, redirect
from django.utils import timezone

from django.shortcuts import render, redirect, get_object_or_404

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

def dashboard(request):
    return render(request, 'equipamentos/dashboard.html')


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

            if perfil and perfil.tipo_usuario == tipo_esperado:
                auth_login(request, usuario)
                return redirect('inicio')

        erro = 'Matrícula ou senha inválida.'

    return render(
        request,
        'equipamentos/login.html',
        {'erro': erro}
    )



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

        # Identifica se o aluno está na etapa de confirmação.
        etapa_confirmacao = request.POST.get('codigo_enviado') == '1'
        verificacao_pendente = etapa_confirmacao

        dados = {
            'matricula': matricula,
            'nome': nome,
            'email': email,
            'semestre': semestre,
        }

        # Valida os dados informados.
        if not all([matricula, nome, email, semestre, senha, confirmar_senha]):
            erro = 'Preencha todos os campos.'

        elif semestre not in ['1', '2', '3', '4', '5']:
            erro = 'Selecione um semestre válido.'

        elif senha != confirmar_senha:
            erro = 'As senhas informadas não são iguais.'

        elif len(senha) < 8:
            erro = 'A senha deve possuir pelo menos 8 caracteres.'

        else:
            # Confere a autorização do aluno.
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

            # PRIMEIRA ETAPA: geração do código.
            elif not etapa_confirmacao:
                codigo_gerado = f'{secrets.randbelow(1000000):06d}'

                # Invalida códigos anteriores ainda não utilizados.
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

            # SEGUNDA ETAPA: confirmação do código.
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
                        erro = 'Código de verificação incorreto.'
                        verificacao_pendente = True

                    else:
                        try:
                            with transaction.atomic():
                                # Confere novamente antes de criar a conta.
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
        'equipamentos/cadastro_aluno.html',
        {
            'erro': erro,
            'sucesso': sucesso,
            'verificacao_pendente': verificacao_pendente,
            'dados': dados,
        }
    )


def cadastro_professor(request):
    return render(request, 'equipamentos/cadastro_professor.html')

# CRUD DE CATEGORIA

def lista_categorias(request):
    categorias = Categoria.objects.all()

    return render(
        request,
        'equipamentos/categorias/lista.html',
        {'categorias': categorias}
    )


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


def detalhes_categoria(request, id):

    categoria = get_object_or_404(
        Categoria,
        id=id
    )

    return render(
        request,
        'equipamentos/categorias/detalhes.html',
        {'categoria': categoria}
    )


def editar_categoria(request, id):

    categoria = get_object_or_404(
        Categoria,
        id=id
    )

    if request.method == 'POST':
        form = CategoriaForm(
            request.POST,
            instance=categoria
        )

        if form.is_valid():
            form.save()
            return redirect(
                'detalhes_categoria',
                id=categoria.id
            )

    else:
        form = CategoriaForm(
            instance=categoria
        )

    return render(
        request,
        'equipamentos/categorias/formulario.html',
        {
            'form': form,
            'titulo': 'Editar categoria'
        }
    )


def excluir_categoria(request, id):

    categoria = get_object_or_404(
        Categoria,
        id=id
    )

    if request.method == 'POST':
        categoria.delete()
        return redirect('lista_categorias')

    return render(
        request,
        'equipamentos/categorias/excluir.html',
        {'categoria': categoria}
    )

# CRUD DE EQUIPAMENTO

def lista_equipamentos(request):
    equipamentos = Equipamento.objects.all()

    return render(
        request,
        'equipamentos/lista.html',
        {'equipamentos': equipamentos}
    )


def novo_equipamento(request):

    if request.method == 'POST':
        form = EquipamentoForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():
            form.save()
            return redirect('lista_equipamentos')

    else:
        form = EquipamentoForm()

    return render(
        request,
        'equipamentos/formulario.html',
        {
            'form': form,
            'titulo': 'Adicionar equipamento'
        }
    )


def detalhes_equipamento(request, id):

    equipamento = get_object_or_404(
        Equipamento,
        id=id
    )

    return render(
        request,
        'equipamentos/detalhes.html',
        {'equipamento': equipamento}
    )


def editar_equipamento(request, id):

    equipamento = get_object_or_404(
        Equipamento,
        id=id
    )

    if request.method == 'POST':
        form = EquipamentoForm(
            request.POST,
            request.FILES,
            instance=equipamento
        )

        if form.is_valid():
            form.save()
            return redirect(
                'detalhes_equipamento',
                id=equipamento.id
            )

    else:
        form = EquipamentoForm(
            instance=equipamento
        )

    return render(
        request,
        'equipamentos/formulario.html',
        {
            'form': form,
            'titulo': 'Editar equipamento'
        }
    )


def excluir_equipamento(request, id):

    equipamento = get_object_or_404(
        Equipamento,
        id=id
    )

    if request.method == 'POST':
        equipamento.delete()
        return redirect('lista_equipamentos')

    return render(
        request,
        'equipamentos/excluir.html',
        {'equipamento': equipamento}
    )

# CRUD DE KIT

def lista_kits(request):
    kits = Kit.objects.all()

    return render(
        request,
        'equipamentos/kits/lista.html',
        {'kits': kits}
    )


def novo_kit(request):

    if request.method == 'POST':
        form = KitForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():
            form.save()
            return redirect('lista_kits')

    else:
        form = KitForm()

    return render(
        request,
        'equipamentos/kits/formulario.html',
        {
            'form': form,
            'titulo': 'Adicionar kit'
        }
    )


def detalhes_kit(request, id):

    kit = get_object_or_404(
        Kit,
        id=id
    )

    return render(
        request,
        'equipamentos/kits/detalhes.html',
        {'kit': kit}
    )


def editar_kit(request, id):

    kit = get_object_or_404(
        Kit,
        id=id
    )

    if request.method == 'POST':
        form = KitForm(
            request.POST,
            request.FILES,
            instance=kit
        )

        if form.is_valid():
            form.save()
            return redirect(
                'detalhes_kit',
                id=kit.id
            )

    else:
        form = KitForm(
            instance=kit
        )

    return render(
        request,
        'equipamentos/kits/formulario.html',
        {
            'form': form,
            'titulo': 'Editar kit'
        }
    )


def excluir_kit(request, id):

    kit = get_object_or_404(
        Kit,
        id=id
    )

    if request.method == 'POST':
        kit.delete()
        return redirect('lista_kits')

    return render(
        request,
        'equipamentos/kits/excluir.html',
        {'kit': kit}
    )

# =========================
# GERENCIAMENTO DE ITENS DO KIT
# =========================

def adicionar_item_kit(request, kit_id):

    kit = get_object_or_404(
        Kit,
        id=kit_id
    )

    if request.method == 'POST':
        form = ItemKitForm(request.POST)

        if form.is_valid():

            item = form.save(commit=False)
            item.kit = kit
            item.save()

            return redirect(
                'detalhes_kit',
                id=kit.id
            )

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


def editar_item_kit(request, id):

    item = get_object_or_404(
        ItemKit,
        id=id
    )

    if request.method == 'POST':
        form = ItemKitForm(
            request.POST,
            instance=item
        )

        if form.is_valid():
            form.save()

            return redirect(
                'detalhes_kit',
                id=item.kit.id
            )

    else:
        form = ItemKitForm(
            instance=item
        )

    return render(
        request,
        'equipamentos/kits/item_formulario.html',
        {
            'form': form,
            'kit': item.kit,
            'titulo': 'Editar equipamento do kit'
        }
    )


def excluir_item_kit(request, id):

    item = get_object_or_404(
        ItemKit,
        id=id
    )

    kit_id = item.kit.id

    if request.method == 'POST':
        item.delete()

        return redirect(
            'detalhes_kit',
            id=kit_id
        )

    return render(
        request,
        'equipamentos/kits/item_excluir.html',
        {
            'item': item
        }
    )

# =========================
# CRUD DE ATIVIDADE
# =========================

def lista_atividades(request):
    atividades = Atividade.objects.all()

    return render(
        request,
        'equipamentos/atividades/lista.html',
        {'atividades': atividades}
    )


def nova_atividade(request):

    if request.method == 'POST':
        form = AtividadeForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('lista_atividades')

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


def detalhes_atividade(request, id):

    atividade = get_object_or_404(
        Atividade,
        id=id
    )

    return render(
        request,
        'equipamentos/atividades/detalhes.html',
        {'atividade': atividade}
    )


def editar_atividade(request, id):

    atividade = get_object_or_404(
        Atividade,
        id=id
    )

    if request.method == 'POST':
        form = AtividadeForm(
            request.POST,
            instance=atividade
        )

        if form.is_valid():
            form.save()

            return redirect(
                'detalhes_atividade',
                id=atividade.id
            )

    else:
        form = AtividadeForm(
            instance=atividade
            
        )

        form.initial['equipamentos'] = atividade.equipamentos.all()

        

    return render(
        request,
        'equipamentos/atividades/formulario.html',
        {
            'form': form,
            'titulo': 'Editar atividade'
        }
    )


def excluir_atividade(request, id):

    atividade = get_object_or_404(
        Atividade,
        id=id
    )

    if request.method == 'POST':
        atividade.delete()
        return redirect('lista_atividades')

    return render(
        request,
        'equipamentos/atividades/excluir.html',
        {'atividade': atividade}
    )
# =========================
# CRUD DE ETAPA
# =========================

def lista_etapas(request):
    etapas = Etapa.objects.all()

    return render(
        request,
        'equipamentos/etapas/lista.html',
        {'etapas': etapas}
    )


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


def detalhes_etapa(request, id):

    etapa = get_object_or_404(
        Etapa,
        id=id
    )

    return render(
        request,
        'equipamentos/etapas/detalhes.html',
        {'etapa': etapa}
    )


def editar_etapa(request, id):

    etapa = get_object_or_404(
        Etapa,
        id=id
    )

    if request.method == 'POST':
        form = EtapaForm(
            request.POST,
            request.FILES,
            instance=etapa
        )

        if form.is_valid():
            form.save()

            return redirect(
                'detalhes_etapa',
                id=etapa.id
            )

    else:
        form = EtapaForm(
            instance=etapa
        )

    return render(
        request,
        'equipamentos/etapas/formulario.html',
        {
            'form': form,
            'titulo': 'Editar etapa'
        }
    )


def excluir_etapa(request, id):

    etapa = get_object_or_404(
        Etapa,
        id=id
    )

    if request.method == 'POST':
        etapa.delete()
        return redirect('lista_etapas')

    return render(
        request,
        'equipamentos/etapas/excluir.html',
        {'etapa': etapa}
    )