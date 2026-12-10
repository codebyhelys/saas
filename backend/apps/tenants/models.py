import uuid

from django.db import models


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