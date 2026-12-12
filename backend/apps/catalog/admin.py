from django.contrib import admin

from apps.core.admin import SuporteReadOnlyAdmin

from .models import Area, ProfissionalServico, Servico

@admin.register(Area)
class AreaAdmin(SuporteReadOnlyAdmin):
    list_display = ("nome", "tenant", "ordem", "ativa")


@admin.register(Servico)
class ServicoAdmin(SuporteReadOnlyAdmin):
    list_display = ("nome", "tenant", "duracao_min", "preco_centavos", "ativo")


@admin.register(ProfissionalServico)
class ProfissionalServicoAdmin(SuporteReadOnlyAdmin):
    list_display = ("profissional", "servico", "tenant")