"""Testes de isolamento entre empresas (tenants)."""

import pytest

from apps.accounts.models import User
from apps.catalog.models import Area, ProfissionalServico, Servico
from apps.core.tenant_context import CrossTenantError, TenantNotSet, tenant_context
from apps.tenants.models import Membership, Profissional, Role


def test_sem_contexto(empresa_a):
    """Consultar sem tenant no contexto deve dar TenantNotSet."""
    with pytest.raises(TenantNotSet):
        list(Servico.objects.all())


def test_manager_filtra(empresa_a, empresa_b):
    """Cada contexto só enxerga os dados da própria empresa."""
    with tenant_context(empresa_a["tenant"].id):
        assert list(Servico.objects.all()) == [empresa_a["servico"]]
    with tenant_context(empresa_b["tenant"].id):
        assert list(Servico.objects.all()) == [empresa_b["servico"]]


def test_save_cruzado(empresa_a, empresa_b):
    """Editar um registro de B no contexto A deve dar CrossTenantError."""
    servico_b = Servico.all_tenants.get(pk=empresa_b["servico"].pk)
    with tenant_context(empresa_a["tenant"].id):
        servico_b.nome = "Invadido"
        with pytest.raises(CrossTenantError):
            servico_b.save()


def test_ps_misturado(empresa_a, empresa_b):
    """Profissional de A com serviço de B deve dar CrossTenantError."""
    with tenant_context(empresa_a["tenant"].id):
        with pytest.raises(CrossTenantError):
            ProfissionalServico.objects.create(
                profissional=empresa_a["profissional"], servico=empresa_b["servico"]
            )


def test_ps_cruzado(empresa_a, empresa_b):
    """Profissional e serviço de B, mas contexto A: deve dar CrossTenantError."""
    with tenant_context(empresa_a["tenant"].id):
        with pytest.raises(CrossTenantError):
            ProfissionalServico.objects.create(
                profissional=empresa_b["profissional"], servico=empresa_b["servico"]
            )


def test_area_cruzada(empresa_a, empresa_b):
    """Serviço de A apontando para a Área de B deve dar CrossTenantError."""
    with tenant_context(empresa_a["tenant"].id):
        with pytest.raises(CrossTenantError):
            Servico.objects.create(
                nome="Corte", duracao_min=30, preco_centavos=4000, area=empresa_b["area"]
            )


def test_membership_cruzada(empresa_a, empresa_b):
    """Profissional de A ligado ao login (Membership) de B deve dar CrossTenantError."""
    # Membership nova de B, ainda sem profissional (a da fixture já tem uma).
    user = User.objects.create_user("recepcao-b@example.com", password="x")
    membership_b = Membership.objects.create(
        tenant=empresa_b["tenant"], user=user, role=Role.RECEPCAO
    )
    with tenant_context(empresa_a["tenant"].id):
        with pytest.raises(CrossTenantError):
            Profissional.objects.create(nome="Intrusa", membership=membership_b)


def test_bulk_create_cruzado(empresa_a, empresa_b):
    """bulk_create com tenant de B no contexto A deve dar CrossTenantError."""
    with tenant_context(empresa_a["tenant"].id):
        with pytest.raises(CrossTenantError):
            Area.objects.bulk_create([Area(tenant=empresa_b["tenant"], nome="Intrusa")])


def test_contexto_texto(empresa_a):
    """Id em texto (vindo de URL/sessão) deve funcionar igual ao UUID."""
    with tenant_context(str(empresa_a["tenant"].id)):
        servico = Servico.objects.get(pk=empresa_a["servico"].pk)
        servico.nome = "Renomeado"
        servico.save()


def test_contexto_invalido():
    """Texto que não é UUID deve ser recusado já na entrada."""
    with pytest.raises(ValueError):
        with tenant_context("nao-e-uuid"):
            pass


def test_bulk_fk_cruzada(empresa_a, empresa_b):
    """bulk_create com FK para outra empresa deve dar CrossTenantError."""
    with tenant_context(empresa_a["tenant"].id):
        with pytest.raises(CrossTenantError):
            ProfissionalServico.objects.bulk_create(
                [ProfissionalServico(profissional=empresa_a["profissional"], servico=empresa_b["servico"])]
            )


def test_update_tenant(empresa_a, empresa_b):
    """update() não pode mudar um registro de empresa."""
    with tenant_context(empresa_a["tenant"].id):
        with pytest.raises(CrossTenantError):
            Servico.objects.update(tenant=empresa_b["tenant"])


def test_update_fk_cruzada(empresa_a, empresa_b):
    """update() não pode apontar para a Área de outra empresa (objeto ou id)."""
    with tenant_context(empresa_a["tenant"].id):
        with pytest.raises(CrossTenantError):
            Servico.objects.update(area=empresa_b["area"])
        with pytest.raises(CrossTenantError):
            Servico.objects.update(area_id=empresa_b["area"].pk)


def test_update_valido(empresa_a):
    """update() normal continua funcionando."""
    with tenant_context(empresa_a["tenant"].id):
        assert Servico.objects.update(nome="Novo", area=None) == 1
        assert Servico.objects.update(area=empresa_a["area"]) == 1
