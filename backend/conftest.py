"""Fixtures compartilhadas. Duas empresas (A e B) para os testes de isolamento."""

import pytest

from apps.accounts.models import User
from apps.catalog.models import Area, Servico
from apps.core.tenant_context import tenant_context
from apps.tenants.models import Membership, Profissional, Role, Tenant, Unidade


def _montar_empresa(slug: str, email: str) -> dict:
    """Cria uma empresa com dono, unidade, profissional, área e serviço."""
    tenant = Tenant.objects.create(slug=slug, nome=f"Empresa {slug}")
    user = User.objects.create_user(email, password="x")
    membership = Membership.objects.create(tenant=tenant, user=user, role=Role.OWNER)

    with tenant_context(tenant.id):
        unidade = Unidade.objects.create(slug="principal", nome="Principal")
        profissional = Profissional.objects.create(nome="Ana", membership=membership)
        area = Area.objects.create(nome="Unhas")
        servico = Servico.objects.create(
            nome="Esmaltação", duracao_min=60, preco_centavos=5000, area=area
        )

    return {
        "tenant": tenant,
        "user": user,
        "membership": membership,
        "unidade": unidade,
        "profissional": profissional,
        "area": area,
        "servico": servico,
    }


@pytest.fixture
def empresa_a(db):
    return _montar_empresa("empresa-a", "a@example.com")


@pytest.fixture
def empresa_b(db):
    return _montar_empresa("empresa-b", "b@example.com")
