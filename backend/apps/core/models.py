import uuid

from django.db import models

from .tenant_context import CrossTenantError, get_current_tenant_id, require_current_tenant_id


def _tem_tenant(model) -> bool:
    """O model tem um campo `tenant`? (TenantScopedModel, Membership...)"""
    return any(f.name == "tenant" for f in model._meta.concrete_fields)


class TenantQuerySet(models.QuerySet):
    """Fecha as escritas em massa, que não passam pelo save()."""

    def bulk_create(self, objs, *args, **kwargs):
        """bulk_create não chama save(): repetimos aqui as regras do tenant."""
        tenant_id = require_current_tenant_id()
        objs = list(objs)
        for obj in objs:
            if obj.tenant_id is None:
                obj.tenant_id = tenant_id
            elif obj.tenant_id != tenant_id:
                raise CrossTenantError(
                    f"bulk_create de {type(obj).__name__} do tenant {obj.tenant_id} "
                    f"no contexto {tenant_id}."
                )
            obj._validar_fks_mesmo_tenant()
        return super().bulk_create(objs, *args, **kwargs)

    def update(self, **kwargs):
        """update() vai direto ao banco: confere os valores antes."""
        tenant_id = require_current_tenant_id()
        for nome, valor in kwargs.items():
            field = self.model._meta.get_field(nome)
            if field.name == "tenant":
                raise CrossTenantError("update() não pode mudar o tenant.")
            if not field.is_relation or valor is None:
                continue
            if not _tem_tenant(field.related_model):
                continue
            pk = getattr(valor, "pk", valor)
            alvo = field.related_model._base_manager.filter(pk=pk, tenant_id=tenant_id)
            if not alvo.exists():
                raise CrossTenantError(f"update() de {field.name} aponta para fora do tenant.")
        return super().update(**kwargs)


class TenantManager(models.Manager.from_queryset(TenantQuerySet)):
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
        self._validar_fks_mesmo_tenant()
        super().save(*args, **kwargs)

    def _validar_fks_mesmo_tenant(self) -> None:
        """Toda FK para um model com tenant precisa ser da MESMA empresa deste registro."""
        for field in self._meta.concrete_fields:
            if not field.is_relation or field.name == "tenant":
                continue
            if getattr(self, field.attname) is None:
                continue  # FK opcional vazia (ex.: Servico sem área)
            if not _tem_tenant(field.related_model):
                continue  # aponta para algo sem empresa (ex.: User)
            relacionado = getattr(self, field.name)
            if relacionado.tenant_id != self.tenant_id:
                raise CrossTenantError(
                    f"{type(self).__name__}.{field.name} é do tenant {relacionado.tenant_id}, "
                    f"o registro é do tenant {self.tenant_id}."
                )
