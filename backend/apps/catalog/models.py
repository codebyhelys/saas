from django.db import models
from django.db.models import Q

from apps.core.models import TenantScopedModel
from apps.core.tenant_context import CrossTenantError


class Area(TenantScopedModel):
    """Agrupador de serviços"""

    nome = models.CharField(max_length=80)
    ordem = models.PositiveSmallIntegerField(default=0)
    ativa = models.BooleanField(default=True)

    class Meta:
        ordering = ["ordem", "nome"]

    def __str__(self) -> str:
        return self.nome


class Servico(TenantScopedModel):
    """Catálogo da EMPRESA: duração e preço padrão."""

    area = models.ForeignKey(Area, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    nome = models.CharField(max_length=120)
    duracao_min = models.PositiveSmallIntegerField()
    preco_centavos = models.PositiveIntegerField()
    buffer_min = models.PositiveSmallIntegerField(default=0)
    ativo = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "serviços"
        constraints = [models.CheckConstraint(condition=Q(duracao_min__gt=0), name="servico_duracao_positiva")]

    def __str__(self) -> str:
        return self.nome


class ProfissionalServico(TenantScopedModel):
    """Quem faz o quê, com duração/preço opcionais próprios da profissional."""

    profissional = models.ForeignKey("tenants.Profissional", on_delete=models.CASCADE, related_name="+")
    servico = models.ForeignKey(Servico, on_delete=models.CASCADE, related_name="+")
    duracao_min = models.PositiveSmallIntegerField(null=True, blank=True)
    preco_centavos = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        verbose_name_plural = "serviços por profissional"
        constraints = [
            models.UniqueConstraint(fields=["profissional", "servico"], name="profissional_servico_unico"),
            models.CheckConstraint(
                condition=Q(duracao_min__isnull=True) | Q(duracao_min__gt=0),
                name="profissional_servico_duracao_positiva",
            ),
        ]

    def save(self, *args, **kwargs):
        if self.profissional.tenant_id != self.servico.tenant_id:
            raise CrossTenantError("Profissional e serviço são de empresas diferentes.")
        super().save(*args, **kwargs)

    @property
    def duracao_efetiva_min(self) -> int:
        return self.duracao_min if self.duracao_min is not None else self.servico.duracao_min

    @property
    def preco_efetivo_centavos(self) -> int:
        if self.preco_centavos is not None:
            return self.preco_centavos
        return self.servico.preco_centavos
