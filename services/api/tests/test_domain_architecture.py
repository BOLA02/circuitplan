"""Architecture test: circuitplan_domain must not import forbidden dependencies.

The domain package must remain independent of the API, web, and infrastructure
layers.  This test statically scans every Python file under
``circuitplan_domain/`` and asserts that none of them import any forbidden
module.
"""

from __future__ import annotations

import ast
import pathlib

import pytest

FORBIDDEN_MODULES = {
    "fastapi",
    "sqlalchemy",
    "alembic",
    "pydantic",
    "psycopg",
    "psycopg2",
    "httpx",
    "requests",
    "next",
    "react",
}

DOMAIN_ROOT = pathlib.Path(__file__).resolve().parents[1] / "src" / "circuitplan_domain"


def _collect_forbidden_imports(tree: ast.AST) -> list[str]:
    """Return a list of forbidden module names found in an AST."""
    found: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                top_level = alias.name.split(".")[0]
                if top_level in FORBIDDEN_MODULES:
                    found.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module is None:
                continue
            top_level = node.module.split(".")[0]
            if top_level in FORBIDDEN_MODULES:
                found.append(node.module)
    return found


def _domain_files() -> list[pathlib.Path]:
    """Return all Python files under the circuitplan_domain package."""
    return sorted(DOMAIN_ROOT.rglob("*.py"))


@pytest.mark.parametrize(
    "file_path",
    _domain_files(),
    ids=lambda p: p.relative_to(DOMAIN_ROOT).as_posix(),
)
def test_no_forbidden_imports(file_path: pathlib.Path) -> None:
    """Each domain file must not import forbidden packages."""
    source = file_path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(file_path))
    forbidden = _collect_forbidden_imports(tree)
    assert not forbidden, (
        f"{file_path.relative_to(DOMAIN_ROOT)} imports forbidden modules: {forbidden}"
    )


def test_domain_package_is_importable() -> None:
    """The domain package can be imported independently of the API package."""
    import circuitplan_domain  # noqa: F401
    from circuitplan_domain.shared.exceptions import DomainError  # noqa: F401
    from circuitplan_domain.shared.identifiers import DomainId  # noqa: F401
    from circuitplan_domain.shared.provenance import Provenance  # noqa: F401
