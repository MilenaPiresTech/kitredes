from .permissoes import pode_gerenciar_catalogo


def permissoes(request):
    return {
        'pode_gerenciar': pode_gerenciar_catalogo(request.user),
    }
