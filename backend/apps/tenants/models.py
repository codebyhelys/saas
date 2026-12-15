import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.core.models import TenantScopedModel

class TenantStatus(models.TextChoices):
    ATIVO = "ativo", "Ativo"
    SUSPENSO = "suspenso", "Suspenso"
    CANCELADO = "cancelado", "Cancelado"

class Role(models.TextChoices):
    OWNER = "owner", "Dono(a)"
    ADMIN = "admin", "Administrador(a)"
    RECEPCAO = "recepcao", "Recepção"
    PROFISSIONAL = "profissional", "Profissional"

class Tenant(models.Model):
    """A empresa cliente do SaaS. Raiz do isolamento de dados e da cobrança."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.SlugField(max_length=60, unique=True) 
    nome = models.CharField(max_length=120)
    timezone = models.CharField(max_length=64, default="America/Sao_Paulo")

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

class Membership(models.Model):
    """Vínculo User <-> Tenant com papel.

    Fica FORA do TenantScopedModel de propósito: é lida ANTES de existir tenant no
    contexto (é ela que diz qual é o tenant do usuário logado).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="memberships")
    role = models.CharField(max_length=14, choices=Role)
    ativo = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["tenant", "user"], name="membership_unica_por_tenant"),
            models.CheckConstraint(condition=Q(role__in=Role.values), name="membership_role_valido"),
        ]

    def __str__(self) -> str:
        return f"{self.user } @ {self.tenant} ({self.role})"

class Profissional(TenantScopedModel):
    """Quem executa o atendimento: o "recurso" que a agenda controla."""

    membership = models.OneToOneField(Membership, null=True, blank=True, on_delete=models.SET_NULL, related_name="profissional")
    nome = models.CharField(max_length=120)
    foto_url = models.URLField(blank=True)
    cor_agenda = models.CharField(max_length=7, default="#6366f1")
    aceita_agendamento_online = models.BooleanField(default=True)
    ativo = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "profissionais"
        constraints = [ models.CheckConstraint( condition=Q(cor_agenda__regex=r"^#[0-9a-fA-F]{6}$"), name="profissional_cor_hex"),]

    def __str__(self) -> str:
        return self.nome
