import pytest

import lauschkiste.common.paths
from lauschkiste.modules.system import restart


@pytest.fixture
def box(monkeypatch, tmp_path):
    """A box with systemd: ``box['state']`` and ``box['jobs']`` are what systemctl says."""
    monkeypatch.setattr(lauschkiste.common.paths, '_home', tmp_path)
    (tmp_path / 'settings').mkdir()
    (tmp_path / 'run').mkdir()
    monkeypatch.setenv('XDG_RUNTIME_DIR', str(tmp_path / 'run'))
    monkeypatch.setattr(restart, 'own_unit', lambda: 'lauschkiste.service')
    says = {'state': 'running\n', 'jobs': ''}
    monkeypatch.setattr(restart, '_systemctl', lambda *args: says['jobs' if args[0] == 'list-jobs' else 'state'])
    says['power_off'] = lambda: (tmp_path / 'run' / 'lauschkiste-started').unlink()
    return says


def test_switching_on_and_off_is_no_restart(box):
    assert restart.started_again() is False
    box.update(state='stopping\n', jobs='12 poweroff.target start waiting\n13 shutdown.target start waiting\n')
    assert restart.starts_again() is False
    box['power_off']()
    assert restart.started_again() is False


@pytest.mark.parametrize('state', ['running\n', 'degraded\n'])
def test_a_restart_of_the_service(box, state):
    restart.started_again()
    box['state'] = state
    assert restart.starts_again() is True
    assert restart.started_again() is True
    box['power_off']()
    assert restart.started_again() is False


def test_a_reboot_counts_for_one_start(box):
    restart.started_again()
    box.update(state='stopping\n', jobs='12 reboot.target start waiting\n13 shutdown.target start waiting\n')
    assert restart.starts_again() is True
    box['power_off']()
    assert restart.started_again() is True
    box['power_off']()
    assert restart.started_again() is False


def test_in_doubt_the_box_is_switched_off(box):
    restart.started_again()
    box['state'] = ''
    assert restart.starts_again() is False


def test_outside_the_service_nothing_is_remembered(box, monkeypatch, tmp_path):
    monkeypatch.setattr(restart, 'own_unit', lambda: None)
    assert restart.started_again() is False
    assert restart.started_again() is False
    assert restart.starts_again() is False
    assert list((tmp_path / 'run').iterdir()) == []
