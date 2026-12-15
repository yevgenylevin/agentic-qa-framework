import ast
import tokenize
from importlib.util import resolve_name
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
TEST_PACKAGES = {"tests", "integration_tests"}


def prohibited_imports(source: str, path: Path) -> list[str]:
    imports = []
    for node in ast.walk(ast.parse(source, filename=path.as_posix())):
        if isinstance(node, ast.Import):
            module = ""
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            if node.level:
                package = ".".join(path.parent.parts)
                # A relative import cannot move above the top-level package.
                if node.level > len(path.parent.parts):
                    continue
                module = resolve_name("." * node.level + module, package)
        else:
            continue

        for alias in node.names:
            name = f"{module}.{alias.name}" if module else alias.name
            parts = name.split(".")
            if parts[0] in TEST_PACKAGES or "conftest" in parts:
                imports.append((alias.lineno, name))

    return [f"{path.as_posix()}:{line}: {name}" for line, name in sorted(imports)]


def test_exercises_do_not_import_test_suites_or_conftest():
    violations = []
    for path in sorted((REPO_ROOT / "exercises").rglob("*.py")):
        with tokenize.open(path) as source:
            violations.extend(prohibited_imports(source.read(), path.relative_to(REPO_ROOT)))

    assert not violations, "Prohibited imports in exercises/\n" + "\n".join(violations)


def test_detector_reports_absolute_imports_and_aliases():
    source = (
        "import tests as suite, integration_tests.gad as gad\n"
        "from tests.helpers import (\n"
        "    builders as make,\n"
        ")\n"
        "from integration_tests.gad import *\n"
        "import conftest as fixtures\n"
        "from vendor.conftest.tools import setup\n"
        "from vendor import conftest as vendor_fixtures\n"
    )
    assert prohibited_imports(source, Path("exercises/demo.py")) == [
        "exercises/demo.py:1: integration_tests.gad",
        "exercises/demo.py:1: tests",
        "exercises/demo.py:3: tests.helpers.builders",
        "exercises/demo.py:5: integration_tests.gad.*",
        "exercises/demo.py:6: conftest",
        "exercises/demo.py:7: vendor.conftest.tools.setup",
        "exercises/demo.py:8: vendor.conftest",
    ]


def test_detector_resolves_relative_imports_from_nested_packages():
    source = (
        "from . import conftest as local_fixtures\n"
        "from ..helpers import conftest as helper_fixtures\n"
        "from ...conftest.tools import setup\n"
        "from ... import tests\n"
        "from ..integration_tests import builders\n"
    )
    assert prohibited_imports(source, Path("exercises/gad/pages/__init__.py")) == [
        "exercises/gad/pages/__init__.py:1: exercises.gad.pages.conftest",
        "exercises/gad/pages/__init__.py:2: exercises.gad.helpers.conftest",
        "exercises/gad/pages/__init__.py:3: exercises.conftest.tools.setup",
    ]


def test_detector_accepts_legitimate_imports_and_ignores_non_import_text():
    source = (
        "# import integration_tests.gad\n"
        "example = 'from tests import conftest'\n"
        "import tests_support, integration_tests_extra, conftest_utils\n"
        "import exercises.gad.accounts as conftest\n"
        "from exercises.gad import environment as tests\n"
        "from vendor.tests import data\n"
        "from . import helpers\n"
        "from ..conftest_utils import builders\n"
    )
    assert prohibited_imports(source, Path("exercises/gad/demo.py")) == []
