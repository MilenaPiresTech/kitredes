from django.shortcuts import render, redirect, get_object_or_404

from .models import Categoria, Equipamento
from .forms import CategoriaForm, EquipamentoForm


def dashboard(request):
    return render(request, 'equipamentos/dashboard.html')


# =========================
# CRUD DE CATEGORIA
# =========================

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


# =========================
# CRUD DE EQUIPAMENTO
# =========================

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