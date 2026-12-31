import importlib.util
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / 'ci' / 'check_pull_request.py'


@pytest.fixture
def script():
    spec = importlib.util.spec_from_file_location('check_pull_request', SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    def commit(files):
        for path, text in files.items():
            target = tmp_path / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(text if isinstance(text, bytes) else text.encode())
        subprocess.run(['git', 'add', '-A'], check=True)
        subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@example.org', '-c', 'commit.gpgsign=false',
                        '-c', 'core.hooksPath=/dev/null', 'commit', '-qm', 'x'], check=True)
        return subprocess.run(['git', 'rev-parse', 'HEAD'], check=True, capture_output=True, text=True).stdout.strip()

    subprocess.run(['git', 'init', '-q'], check=True)
    return commit


@pytest.mark.parametrize('path', ['AGENTS.md', 'packages/cli/Claude.md', '.claude/settings.json', '.claude',
                                  '.github/workflows/new.yml', 'ci/build_wheels.sh', 'install.sh', '.mcp.json'])
def test_files_that_agents_git_or_ci_follow_are_sensitive(script, path):
    assert script.sensitive(path)


@pytest.mark.parametrize('path', ['README.md', 'packages/webapp/src/App.jsx', 'documentation/ci/notes.md'])
def test_ordinary_files_are_not_sensitive(script, path):
    assert not script.sensitive(path)


def test_invisible_characters_are_found_but_emoji_are_fine(script):
    assert script.invisible('a\u200bb\u202ec') == ['U+200B', 'U+202E']
    assert script.invisible('x\U000e0041\u3164') == ['U+E0041', 'U+3164']
    assert script.invisible('a\ufe0f\ufe0f') and script.invisible('⚠\ufe0f\ufe0f')
    assert script.invisible('⚠\ufe0f 1\ufe0f\u20e3 👩\u200d💻 🏳\ufe0f\u200d🌈 äöü') == []


def test_only_what_the_pull_request_changes_is_reported(script, repo, capsys):
    base = repo({'AGENTS.md': 'rules\n', 'old.md': 'was\u200b here\n'})
    harmless = repo({'old.md': 'was\u200b here\nnew\n', 'image.png': b'\x89PNG\xff\xfe'})
    assert script.main(base, harmless) == 0

    head = repo({'AGENTS.md': 'rules\nmore\n', 'readme.md': 'one\ntwo\u2063\n'})
    assert script.check(base, head) == (['AGENTS.md'], ['readme.md:2: U+2063'])
    assert script.main(base, head) == 1
    assert 'AGENTS.md' in capsys.readouterr().out


def test_changes_on_the_base_since_then_do_not_count(script, repo):
    start = repo({'a.txt': 'a\n'})
    base = repo({'AGENTS.md': 'new on main\n'})
    subprocess.run(['git', 'checkout', '-q', start], check=True)
    assert script.check(base, repo({'a.txt': 'b\n'})) == ([], [])
