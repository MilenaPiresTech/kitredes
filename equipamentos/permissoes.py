from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def pode_gerenciar(usuario):
    """Administradores (staff) e professores podem cadastrar, editar e excluir."""
    if not usuario.is_authenticated:
        return False

    if usuario.is_staff:
        return True

    perfil = getattr(usuario, 'perfil', None)
    return perfil is not None and perfil.tipo_usuario == 'professor'


def gerente_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not pode_gerenciar(request.user):
            messages.error(
                request,
                'Você não tem permissão para realizar essa ação.'
            )
            return redirect('inicio')
        return view(request, *args, **kwargs)

    return login_required(login_url='login')(wrapper)
