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

    def get_readonly_fields(self, request, obj=None):
        # Todos os campos como texto: o Django nem monta o formulário. Sem isso, o campo de um
        # FK para outro model por tenant (ex.: Servico.area) consulta o manager padrão e
        # estoura TenantNotSet ao abrir a página.
        return [f.name for f in self.model._meta.fields]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
