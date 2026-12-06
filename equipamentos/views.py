from django.shortcuts import render, redirect, get_object_or_404

from .models import (
    Categoria,
    Equipamento,
    Kit,
    ItemKit,
    Atividade,
    Etapa,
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
    return render(request, 'equipamentos/login.html')

def cadastro_aluno(request):
    return render(request, 'equipamentos/cadastro_aluno.html')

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