from django.contrib import admin

from apps.core.admin import SuporteReadOnlyAdmin
from .models import Membership, Profissional, Tenant, Unidade

@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ("nome", "slug", "status", "criado_em")
    search_fields = ("nome", "slug")
    prepopulated_fields = {"slug": ("nome",)}

@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ("user", "tenant", "role", "ativo")
    list_filter = ("role", "ativo")

@admin.register(Unidade)
class UnidadeAdmin(SuporteReadOnlyAdmin):
    list_display = ("nome", "slug", "tenant", "ativa")


@admin.register(Profissional)
class ProfissionalAdmin(SuporteReadOnlyAdmin):
    list_display = ("nome", "tenant", "membership", "ativo")
