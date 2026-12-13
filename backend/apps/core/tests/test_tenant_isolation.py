"""Testes de isolamento entre empresas (tenants)."""

import pytest

from apps.catalog.models import Servico
from apps.core.tenant_context import TenantNotSet, tenant_context


def test_sem_tenant_no_contexto_levanta_erro(empresa_a):
    with pytest.raises(TenantNotSet):
        list(Servico.objects.all())


def test_manager_so_enxerga_o_tenant_do_contexto(empresa_a, empresa_b):
    with tenant_context(empresa_a["tenant"].id):
        assert list(Servico.objects.all()) == [empresa_a["servico"]]
    with tenant_context(empresa_b["tenant"].id):
        assert list(Servico.objects.all()) == [empresa_b["servico"]]
