from django.urls import path

from . import views


urlpatterns = [
    # Dashboard
    path(
        '',
        views.dashboard,
        name='dashboard'
    ),

    # =========================
    # CRUD DE CATEGORIA
    # =========================

    path(
        'categorias/',
        views.lista_categorias,
        name='lista_categorias'
    ),

    path(
        'categorias/nova/',
        views.nova_categoria,
        name='nova_categoria'
    ),

    path(
        'categorias/<int:id>/',
        views.detalhes_categoria,
        name='detalhes_categoria'
    ),

    path(
        'categorias/<int:id>/editar/',
        views.editar_categoria,
        name='editar_categoria'
    ),

    path(
        'categorias/<int:id>/excluir/',
        views.excluir_categoria,
        name='excluir_categoria'
    ),

    # =========================
    # CRUD DE EQUIPAMENTO
    # =========================

    path(
        'equipamentos/',
        views.lista_equipamentos,
        name='lista_equipamentos'
    ),

    path(
        'equipamentos/novo/',
        views.novo_equipamento,
        name='novo_equipamento'
    ),

    path(
        'equipamentos/<int:id>/',
        views.detalhes_equipamento,
        name='detalhes_equipamento'
    ),

    path(
        'equipamentos/<int:id>/editar/',
        views.editar_equipamento,
        name='editar_equipamento'
    ),

    path(
        'equipamentos/<int:id>/excluir/',
        views.excluir_equipamento,
        name='excluir_equipamento'
    ),
]