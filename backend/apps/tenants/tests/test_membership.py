"""Regras da Membership (vínculo usuário ↔ empresa)."""

import pytest
from django.db import IntegrityError, transaction

from apps.accounts.models import User
from apps.tenants.models import Membership


def test_role_obrigatorio(empresa_a):
    """Membership sem papel explícito não pode ser criada."""
    user = User.objects.create_user("novo@example.com", password="x")
    with pytest.raises(IntegrityError), transaction.atomic():
        Membership.objects.create(tenant=empresa_a["tenant"], user=user)
