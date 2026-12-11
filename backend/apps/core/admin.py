from django.contrib import admin


class SuporteReadOnlyAdmin(admin.ModelAdmin):
    """Admin de suporte para models por tenant: vê TODAS as empresas, mas só leitura.

    Usa all_tenants porque o admin roda sem tenant no contexto. É só leitura porque
    a validação de formulário do Django usa o manager padrão (que exige tenant)
    e porque editar dados de cliente por aqui pularia as regras do sistema.
    """

    list_filter = ("tenant",)

    def get_queryset(self, request):
        return self.model.all_tenants.all()

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
