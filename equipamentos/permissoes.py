from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def eh_administrador(usuario):
    return usuario.is_authenticated and usuario.is_staff


def pode_gerenciar_catalogo(usuario):
    """Administrador e professor gerenciam o conteúdo (cadastro, edição e exclusão)."""
    if not usuario.is_authenticated:
        return False

    if usuario.is_staff:
        return True

    perfil = getattr(usuario, 'perfil', None)
    return perfil is not None and perfil.tipo_usuario == 'professor'


def _restrito(teste, mensagem):
    def decorador(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if not teste(request.user):
                messages.error(request, mensagem)
                return redirect('inicio')
            return view(request, *args, **kwargs)

        return login_required(login_url='login')(wrapper)

    return decorador


catalogo_required = _restrito(
    pode_gerenciar_catalogo,
    'Você não tem permissão para realizar essa ação.'
)
