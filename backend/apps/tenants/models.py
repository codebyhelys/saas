import uuid

from django.db import models

from apps.core.models import TenantScopedModel


class TenantStatus(models.TextChoices):
    ATIVO = "ativo", "Ativo"
    SUSPENSO = "suspenso", "Suspenso"
    CANCELADO = "cancelado", "Cancelado"


class Tenant(models.Model):
    """A empresa cliente do SaaS. Raiz do isolamento de dados e da cobrança."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.SlugField(max_length=60, unique=True) 
    nome = models.CharField(max_length=120)
    timezone = models.CharField(max_length=64, default="America/Sao_Paulo")

    # Regras da agenda
    slot_intervalo_min = models.PositiveSmallIntegerField(default=30)
    antecedencia_min_horas = models.PositiveSmallIntegerField(default=2)
    janela_max_dias = models.PositiveSmallIntegerField(default=60)
    cancelamento_limite_horas = models.PositiveSmallIntegerField(default=12)

    status = models.CharField(max_length=12, choices=TenantStatus, default=TenantStatus.ATIVO)
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.nome


class Unidade(TenantScopedModel):
    """Filial/ponto de atendimento. Toda empresa nasce com uma."""

    slug = models.SlugField(max_length=60)
    nome = models.CharField(max_length=120)
    endereco = models.CharField(max_length=255, blank=True)
    maps_url = models.URLField(blank=True)
    whatsapp_e164 = models.CharField(max_length=20, blank=True)
    ativa = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["tenant", "slug"], name="unidade_slug_unico_por_tenant"),
        ]

    def __str__(self) -> str:
        return self.nome
