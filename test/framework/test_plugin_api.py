"""Plugins import from ``lauschkiste.plugin_api`` only; everything else in the core is internal."""

import ast
import subprocess
import sys
from pathlib import Path

import pytest

import lauschkiste
from lauschkiste import plugin_api

ROOT = Path(__file__).resolve().parents[2]
PLUGIN_FILES = sorted((ROOT / 'packages' / 'plugins').glob('*/src/**/*.py'))
CORE_FILES = sorted(Path(lauschkiste.__file__).parent.rglob('*.py'))


def _core_imports(path):
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module == 'lauschkiste':
            names = [f'lauschkiste.{alias.name}' for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [node.module or '']
        else:
            continue
        yield from (name for name in names if name.split('.')[0] == 'lauschkiste')


@pytest.mark.parametrize('path', PLUGIN_FILES, ids=lambda p: '/'.join(p.parts[-2:]))
def test_bundled_plugins_import_only_the_plugin_api(path):
    assert set(_core_imports(path)) <= {'lauschkiste.plugin_api'}


def test_the_core_does_not_import_the_plugin_api():
    allowed = Path(lauschkiste.__file__).parent / 'framework' / 'interfaces.py'
    users = [path for path in CORE_FILES if 'lauschkiste.plugin_api' in set(_core_imports(path))]
    assert users == [allowed]


def test_every_name_is_listed():
    names = {name for name, value in vars(plugin_api).items()
             if not name.startswith('_') and not isinstance(value, type(sys))}
    assert names == set(plugin_api.__all__)


def test_the_plugin_api_does_not_load_the_web_server():
    code = "import sys, lauschkiste.plugin_api; sys.exit('fastapi' in sys.modules)"
    assert subprocess.run([sys.executable, '-c', code]).returncode == 0


def test_the_described_plugin_api_does_not_name_internal_modules():
    from lauschkiste.framework.interfaces import describe_contract

    assert [text for text in describe_contract()['plugin_api'].values() if 'lauschkiste.' in text] == []
