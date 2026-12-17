import pytest
from django.contrib.auth import authenticate
from django.db import IntegrityError, transaction

from apps.accounts.models import User

def test_email_normalizado(db):
    user = User.objects.create(email="  Joao@Example.COM ")
    assert user.email == "joao@example.com"

def test_email_duplicado_maiuscula(db):
    """Mesmo e-mail com outra caixa não pode virar uma segunda conta."""
    User.objects.create_user("joao@example.com", password="x")
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.create(email="JOAO@example.com")


def test_banco_barra_duplicado_em_massa(db):
    """bulk_create não chama save(): quem barra é o banco."""
    User.objects.create_user("joao@example.com", password="x")
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.bulk_create([User(email="JOAO@example.com")])


def test_login_ignora_caixa(db):
    """Digitar o e-mail com maiúsculas no login deve funcionar."""
    User.objects.create_user("joao@example.com", password="segredo")
    assert authenticate(username="Joao@Example.com", password="segredo") is not None