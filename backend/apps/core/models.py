import uuid

from django.db import models

from .tenant_context import CrossTenantError, get_current_tenant_id, require_current_tenant_id


class TenantManager(models.Manager):
    """Só enxerga o tenant do contexto. Sem tenant no contexto: TenantNotSet."""

    def get_queryset(self):
        tenant_id = require_current_tenant_id()
        return super().get_queryset().filter(tenant_id=tenant_id)


class TenantScopedModel(models.Model):
    """Base de toda tabela de negócio."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey("tenants.Tenant", on_delete=models.CASCADE, related_name="+")

    objects = TenantManager()  # o PRIMEIRO manager é o padrão: seguro por padrão
    all_tenants = models.Manager()  # escape explícito: admin interno, jobs, testes

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        ctx_tenant = get_current_tenant_id()
        if self.tenant_id is None:
            self.tenant_id = require_current_tenant_id()
        elif ctx_tenant is not None and self.tenant_id != ctx_tenant:
            raise CrossTenantError(
                f"{type(self).__name__} é do tenant {self.tenant_id}, contexto é {ctx_tenant}."
            )
        super().save(*args, **kwargs)
