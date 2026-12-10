from django.contrib import admin

from .models import Tenant

@admin.register(Tenant)
class TenantAdimin(admin.ModelAdmin):
    list_display = ("nome", "slug", "status", "criado_em")
    search_fields = ("nome", "slug")
    prepopulated_fields = {"slug": ("nome",)}