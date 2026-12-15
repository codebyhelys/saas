import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar

_current_tenant_id: ContextVar[uuid.UUID | None] = ContextVar("current_tenant_id", default=None)


class TenantNotSet(RuntimeError):
    """Tentou acessar dados de uma empresa sem dizer qual."""


class CrossTenantError(RuntimeError):
    """Tentou gravar um registro de uma empresa estando no contexto de outra."""


def get_current_tenant_id() -> uuid.UUID | None:
    return _current_tenant_id.get()


def require_current_tenant_id() -> uuid.UUID:
    tenant_id = _current_tenant_id.get()
    if tenant_id is None:
        raise TenantNotSet("Nenhum tenant no contexto.")
    return tenant_id


@contextmanager
def tenant_context(tenant_id: uuid.UUID | str) -> Iterator[None]:
    tenant_id = uuid.UUID(str(tenant_id))  # aceita texto; lixo vira ValueError aqui
    token = _current_tenant_id.set(tenant_id)
    try:
        yield
    finally:
        _current_tenant_id.reset(token) 