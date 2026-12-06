
from django.contrib import admin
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


admin.site.register(Categoria)
admin.site.register(Equipamento)
admin.site.register(Kit)
admin.site.register(ItemKit)
admin.site.register(Atividade)
admin.site.register(Etapa)


@admin.register(AutorizacaoAcesso)
class AutorizacaoAcessoAdmin(admin.ModelAdmin):
    list_display = (
        'matricula',
        'email',
        'tipo_usuario',
        'situacao',
        'autorizado',
    )
    search_fields = ('matricula', 'email')
    list_filter = ('tipo_usuario', 'situacao', 'autorizado')


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'matricula', 'tipo_usuario')
    search_fields = ('matricula', 'usuario__username')


@admin.register(CodigoVerificacao)
class CodigoVerificacaoAdmin(admin.ModelAdmin):
    list_display = ('matricula', 'email', 'expira_em', 'usado')
    search_fields = ('matricula', 'email')


@admin.register(SolicitacaoProfessor)
class SolicitacaoProfessorAdmin(admin.ModelAdmin):
    list_display = (
        'nome',
        'matricula',
        'email',
        'disciplina',
        'status',
    )
    list_filter = ('status',)
    search_fields = ('nome', 'matricula', 'email')
