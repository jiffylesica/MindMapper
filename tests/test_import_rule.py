"""Acceptance test for section 02: only llm.py may import the anthropic library."""
import ast
from pathlib import Path

SOURCE_FOLDER = Path(__file__).parent.parent / "src" / "MindMap"
ALLOWED_FILE = SOURCE_FOLDER / "llm.py"


def imported_libraries(file):
    """Return the names of the libraries a Python file imports."""
    names = set()
    for node in ast.walk(ast.parse(file.read_text())):
        if isinstance(node, ast.Import):
            for item in node.names:
                names.add(item.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            names.add(node.module.split(".")[0])
    return names


def test_only_llm_py_imports_anthropic():
    files = list(SOURCE_FOLDER.rglob("*.py"))
    assert ALLOWED_FILE in files  # we are looking in the right folder
    rule_breakers = [
        str(file.relative_to(SOURCE_FOLDER))
        for file in files
        if file != ALLOWED_FILE and "anthropic" in imported_libraries(file)
    ]
    assert rule_breakers == []
