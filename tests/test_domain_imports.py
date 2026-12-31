"""El dominio no importa la tabla de temas: le llega como parámetro (C12 de la 007-mejora)."""

import ast
from pathlib import Path

import pytest

DOMAIN = Path(__file__).parent.parent / "src" / "tendencias_bot" / "domain"
FORBIDDEN = {"temas", "ideas_temas"}


def imported_names(path):
    names = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names |= {part for alias in node.names for part in alias.name.split(".")}
        elif isinstance(node, ast.ImportFrom):
            names |= set((node.module or "").split(".")) | {alias.name for alias in node.names}
    return names


@pytest.mark.parametrize("path", sorted(DOMAIN.glob("*.py")), ids=lambda path: path.name)
def test_c12_no_domain_file_imports_the_topics_data(path):
    assert not imported_names(path) & FORBIDDEN


def test_c12_the_check_sees_a_forbidden_import(tmp_path):
    sample = tmp_path / "sample.py"
    sample.write_text("from tendencias_bot.temas import TOPICS\n", encoding="utf-8")

    assert imported_names(sample) & FORBIDDEN
