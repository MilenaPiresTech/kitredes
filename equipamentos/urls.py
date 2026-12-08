from django.urls import path

from . import views


urlpatterns = [

 # Página inicial
    path(
    'inicio/',
    views.dashboard,
    name='inicio'
),

path('logout/', views.logout_view, name='logout'),

# Página de login
    path(
    'login/',
    views.login,
    name='login'
),

# Área do aluno
path(
    'aluno/painel/',
    views.painel_aluno,
    name='painel_aluno'
),

# Atividades disponíveis para o aluno
path(
    'aluno/atividades/',
    views.atividades_aluno,
    name='atividades_aluno'
),

# Detalhes da atividade para o aluno
path(
    'aluno/atividades/<int:id>/',
    views.detalhes_atividade_aluno,
    name='detalhes_atividade_aluno'
),

#Cadastro aluno
path(
    'cadastro/aluno/',
    views.cadastro_aluno,
    name='cadastro_aluno'
),

#Cadastro professor 
path(
    'cadastro/professor/',
    views.cadastro_professor,
    name='cadastro_professor'
),

# Cadastro de professor após aprovação
path(
    'cadastro/professor/conta/',
    views.finalizar_cadastro_professor,
    name='finalizar_cadastro_professor'
),

# Gerenciamento administrativo de professores
path(
    'administracao/professores/solicitacoes/',
    views.solicitacoes_professores,
    name='solicitacoes_professores'
),

path(
    'administracao/professores/<int:id>/aprovar/',
    views.aprovar_solicitacao_professor,
    name='aprovar_solicitacao_professor'
),

path(
    'administracao/professores/<int:id>/recusar/',
    views.recusar_solicitacao_professor,
    name='recusar_solicitacao_professor'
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

    # =========================
    # CRUD DE KIT
    # =========================

    path(
        'kits/',
        views.lista_kits,
        name='lista_kits'
    ),

    path(
        'kits/novo/',
        views.novo_kit,
        name='novo_kit'
    ),

    path(
        'kits/<int:id>/',
        views.detalhes_kit,
        name='detalhes_kit'
    ),

    path(
        'kits/<int:id>/editar/',
        views.editar_kit,
        name='editar_kit'
    ),

    path(
        'kits/<int:id>/excluir/',
        views.excluir_kit,
        name='excluir_kit'
    ),

        # =========================
    # ITENS DO KIT
    # =========================

    path(
        'kits/<int:kit_id>/itens/novo/',
        views.adicionar_item_kit,
        name='adicionar_item_kit'
    ),

    path(
        'kits/itens/<int:id>/editar/',
        views.editar_item_kit,
        name='editar_item_kit'
    ),

    path(
        'kits/itens/<int:id>/excluir/',
        views.excluir_item_kit,
        name='excluir_item_kit'
    ),

        # =========================
    # CRUD DE ATIVIDADE
    # =========================

    path(
        'atividades/',
        views.lista_atividades,
        name='lista_atividades'
    ),

    path(
        'atividades/nova/',
        views.nova_atividade,
        name='nova_atividade'
    ),

    path(
        'atividades/<int:id>/',
        views.detalhes_atividade,
        name='detalhes_atividade'
    ),

    path(
        'atividades/<int:id>/editar/',
        views.editar_atividade,
        name='editar_atividade'
    ),

    path(
        'atividades/<int:id>/excluir/',
        views.excluir_atividade,
        name='excluir_atividade'
    ),

    # =========================
# CRUD DE ETAPA
# =========================

path(
    'etapas/',
    views.lista_etapas,
    name='lista_etapas'
),
path(
    'etapas/nova/',
    views.nova_etapa,
    name='nova_etapa'
),
path(
    'etapas/<int:id>/',
    views.detalhes_etapa,
    name='detalhes_etapa'
),
path(
    'etapas/<int:id>/editar/',
    views.editar_etapa,
    name='editar_etapa'
),
path(
    'etapas/<int:id>/excluir/',
    views.excluir_etapa,
    name='excluir_etapa'
),

path(
    'configuracoes/',
    views.configuracoes_professor,
    name='configuracoes_professor'
),

# =========================
# ÁREA ADMINISTRATIVA
# =========================

path(
    'administracao/login/',
    views.login_administrador,
    name='login_administrador'
),

path(
    'administracao/painel/',
    views.painel_administrativo,
    name='painel_administrativo'
),

]

