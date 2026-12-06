"""Unit tests that every third-party module the package imports is a declared dependency.

The development environment has many more packages than an install of taskfile-help
(tomli, for one, comes with the dev tools), so an import of an undeclared package passes
every other test and only fails for users.
"""

import ast
from importlib.metadata import packages_distributions
from pathlib import Path
import re
import sys
import tomllib


PROJECT_ROOT = Path(__file__).resolve().parents[2]
PACKAGE_DIR = PROJECT_ROOT / "src" / "taskfile_help"


def _normalize(name: str) -> str:
    """Return the PEP 503 normalized form of a distribution name."""
    return re.sub(r"[-_.]+", "-", name).lower()


def _declared_dependencies() -> set[str]:
    """Return the normalized names of the dependencies declared in pyproject.toml."""
    with (PROJECT_ROOT / "pyproject.toml").open("rb") as f:
        requirements = tomllib.load(f)["project"]["dependencies"]
    return {_normalize(re.split(r"[\s<>=!~;\[]", requirement, maxsplit=1)[0]) for requirement in requirements}


def _imported_top_level_modules() -> set[str]:
    """Return the top-level modules the package's source imports, absolute imports only."""
    modules: set[str] = set()
    for path in PACKAGE_DIR.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                modules.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                modules.add(node.module.split(".")[0])
    return modules


def _third_party_modules() -> set[str]:
    """Return the imported modules that are neither the standard library nor the package."""
    return {
        module
        for module in _imported_top_level_modules()
        if module not in sys.stdlib_module_names and module not in {"taskfile_help", "__future__"}
    }


def test_third_party_imports_are_declared_dependencies() -> None:
    """Every third-party module imported comes from a dependency in pyproject.toml."""
    declared = _declared_dependencies()
    distributions = packages_distributions()
    undeclared = {
        module
        for module in _third_party_modules()
        if not {_normalize(dist) for dist in distributions.get(module, [])} & declared
    }
    assert not undeclared, f"imported but not declared in [project] dependencies: {sorted(undeclared)}"


def test_the_dependency_check_finds_imports() -> None:
    """The check sees the package's real third-party imports (yaml, dotenv)."""
    assert {"yaml", "dotenv"} <= _third_party_modules()
