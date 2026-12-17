"""Stubs de infraestrutura local para testes (DEC-045/T12).

Finalidade: Fornecer objetos descartáveis (SQLite :memory:, pyproject.toml
fictício, envs) para testes unitários e de integração sem dependências externas.

IMPORTANTE: Este pacote é consumido DIRETAMENTE por testes em tests/ via
``from src.stubs import ...`` e ``from src.stubs.infra import ...``.
NÃO mover para tests/support/ sem refatorar os imports em todos os testes.

Stubs disponíveis:
- ``StubDatabase`` / ``create_stub_db``: SQLite descartável em :memory:
- ``write_stub_pyproject`` / ``create_stub_pyproject``: pyproject.toml fictício em tempfile
- ``StubEnvironment`` / ``create_stub_env``: variáveis de ambiente isoladas
"""

from .infra import (  # noqa: F401
    STUB_PYPROJECT_CONTENT,
    SQLiteStub,
    StubDatabase,
    StubEnv,
    StubEnvironment,
    StubSQLite,
    create_pyproject_stub,
    create_sqlite_stub,
    create_stub_database,
    create_stub_db,
    create_stub_env,
    create_stub_pyproject,
    stub_database,
    write_pyproject_stub,
    write_stub_pyproject,
)

__all__ = [
    "STUB_PYPROJECT_CONTENT",
    "StubDatabase",
    "StubEnvironment",
    "StubSQLite",
    "SQLiteStub",
    "create_stub_db",
    "create_stub_database",
    "create_sqlite_stub",
    "stub_database",
    "write_stub_pyproject",
    "create_stub_pyproject",
    "create_pyproject_stub",
    "write_pyproject_stub",
    "create_stub_env",
    "StubEnv",
]
