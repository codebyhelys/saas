from django.contrib import admin

from apps.core.admin import SuporteReadOnlyAdmin
from .models import Membership, Profissional, Tenant, Unidade

class SomenteSuperusuarioAdmin(admin.ModelAdmin):
    """Só superusuário cria e edita; ninguém exclui."""

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return False

@admin.register(Tenant)
class TenantAdmin(SomenteSuperusuarioAdmin):
    list_display = ("nome", "slug", "status", "criado_em")
    search_fields = ("nome", "slug")
    prepopulated_fields = {"slug": ("nome",)}

@admin.register(Membership)
class MembershipAdmin(SomenteSuperusuarioAdmin):
    list_display = ("user", "tenant", "role", "ativo")
    list_filter = ("role", "ativo")

@admin.register(Unidade)
class UnidadeAdmin(SuporteReadOnlyAdmin):
    list_display = ("nome", "slug", "tenant", "ativa")


@admin.register(Profissional)
class ProfissionalAdmin(SuporteReadOnlyAdmin):
    list_display = ("nome", "tenant", "membership", "ativo")
