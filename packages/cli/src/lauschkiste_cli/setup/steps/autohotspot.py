"""A WiFi hotspot of the box where no known network is in reach."""

import re
import secrets
import sys

import lauschkiste.common.paths
from lauschkiste_cli.setup.base import Question, Step
from lauschkiste_cli.setup.system import SetupError


def _random_password(ctx=None):
    """Easy to type on a phone: no signs that look alike."""
    return '-'.join(''.join(secrets.choice('abcdefghjkmnpqrstuvwxyz23456789') for _ in range(4)) for _ in range(3))


def _validate_ssid(value):
    if not 1 <= len(value.encode()) <= 32:
        return 'The SSID must have 1 to 32 characters.'
    return 'The SSID must not contain ; or \\.' if re.search(r'[;\\]', value) else None


def _validate_password(value):
    return None if re.fullmatch(r'[ -~]{8,63}', value) else 'The password must have 8 to 63 letters, digits or signs.'


def _validate_ip(value):
    return None if re.fullmatch(r'(\d{1,3}\.){3}\d{1,3}', value) else 'Please enter an IPv4 address like 10.0.0.1.'


class AutohotspotStep(Step):
    name = 'autohotspot'
    title = 'WiFi hotspot when no known WiFi is in range'
    needs = ('system_setup',)
    questions = (
        Question('autohotspot', 'Open a WiFi hotspot when no known WiFi is in range?', default=False,
                 help='If no known WiFi is found (also after a reboot, or when the WiFi is away) and no network cable is '
                      'connected, the box opens its own network and is reachable only there. '
                      'No removes a hotspot set up earlier.'),
        Question('autohotspot_ssid', 'Hotspot name (SSID)', kind='text', validate=_validate_ssid,
                 default=lambda ctx: ctx.system.output('hostname')[:32],
                 when=lambda a: a.get('autohotspot')),
        Question('autohotspot_password', 'Hotspot password', kind='text', default=_random_password,
                 validate=_validate_password, when=lambda a: a.get('autohotspot')),
        Question('autohotspot_ip', 'Hotspot IP address', kind='text', default='10.0.0.1',
                 validate=_validate_ip, when=lambda a: a.get('autohotspot')),
    )
    PROFILE = 'Lauschkiste_Hotspot'
    UUID = '5b0f6c0e-6f0a-4d53-9f0e-1a7c3b1f5e21'
    PROFILE_FILE = f'/etc/NetworkManager/system-connections/{PROFILE}.nmconnection'
    #: A temporary copy of NetworkManager, which would hide the saved profile
    PROFILE_COPY = f'/run/NetworkManager/system-connections/{PROFILE}.nmconnection'
    PROGRAM = '/usr/local/sbin/lauschkiste-hotspot'
    SERVICE = 'lauschkiste-hotspot.service'
    FIRMWARE_HELP = ('Look for a newer one with `sudo apt update && sudo apt install --only-upgrade firmware-brcm80211`, '
                     'restart the box and run `lauschctl setup autohotspot` again. Raspberry Pi OS Bookworm has none for '
                     'the Raspberry Pi 3B and Zero W: there the hotspot needs Trixie')
    SERVICE_FILE = f'/etc/systemd/system/{SERVICE}'
    #: The script and units of versions before 0.1.0
    OLD_TIMER = 'autohotspot.timer'
    OLD_FILES = ('/usr/bin/autohotspot', '/etc/systemd/system/autohotspot.service',
                 '/etc/systemd/system/autohotspot.timer')

    @classmethod
    def installed(cls, system) -> bool:
        return any(system.exists(path) for path in (cls.PROGRAM, cls.SERVICE_FILE, *cls.OLD_FILES))

    @classmethod
    def uninstall(cls, system) -> None:
        """Whoever is on the hotspot loses the connection."""
        for unit in (cls.SERVICE, cls.OLD_TIMER):
            system.run('systemctl', 'disable', '--now', unit, root=True, check=False)
        for path in (cls.PROGRAM, cls.SERVICE_FILE, *cls.OLD_FILES):
            system.remove(path, root=True)
        system.run('systemctl', 'daemon-reload', root=True, check=False)
        system.run('nmcli', 'connection', 'delete', 'id', cls.PROFILE, root=True, check=False)

    def relevant(self, ctx):
        return ctx.system.unit_enabled('NetworkManager.service') and self._device(ctx) is not None

    def wanted(self, ctx):
        return bool(ctx.answer('autohotspot')) or self._to_remove(ctx)

    def _to_remove(self, ctx):
        """Never with ``--yes``: an update must not take away the way into the box."""
        return not ctx.answer('autohotspot') and not ctx.assume_yes and self.installed(ctx.system)

    def title_for(self, ctx):
        return 'Remove the WiFi hotspot (a connection over it ends)' if self._to_remove(ctx) else self.title

    def packages(self, ctx):
        return ['iw', 'dnsmasq-base'] if ctx.answer('autohotspot') else []

    @staticmethod
    def _nmcli(ctx, *args) -> str:
        return ctx.system.output('env', 'LC_ALL=C.UTF-8', 'nmcli', *args)

    def _device(self, ctx):
        """(name, state) of the first WiFi device, None without one."""
        for line in self._nmcli(ctx, '-t', '-f', 'DEVICE,TYPE,STATE', 'device').splitlines():
            device, kind, state = (line.split(':') + ['', ''])[:3]
            if kind == 'wifi':
                return device, state
        return None

    def _fill(self, ctx, name) -> str:
        values = {
            'PROGRAM': self.PROGRAM, 'PROFILE': self.PROFILE, 'UUID': self.UUID, 'DEVICE': self._device(ctx)[0],
            'SSID': ctx.answer('autohotspot_ssid'), 'IP': ctx.answer('autohotspot_ip'),
            'PASSWORD': re.sub(r'^ ', r'\\s', str(ctx.answer('autohotspot_password')).replace('\\', r'\\')),
        }
        text = lauschkiste.common.paths.resource('hotspot', name).read_text()
        return re.sub(r'%%(\w+)%%', lambda m: str(values[m.group(1)]), text)

    def _files(self, ctx) -> dict:
        return {
            self.PROGRAM: lauschkiste.common.paths.resource('hotspot', 'hotspot.py').read_text(),
            self.SERVICE_FILE: self._fill(ctx, 'hotspot.service'),
        }

    def _profile_problem(self, ctx):
        """The profile holds the password: only root can read it."""
        saved = ctx.system.read(self.PROFILE_FILE) or ctx.system.output('sudo', '-n', 'cat', self.PROFILE_FILE)
        if saved:
            return saved.strip() != self._fill(ctx, 'hotspot.nmconnection').strip()
        return self._nmcli(ctx, '-g', 'connection.uuid', 'connection', 'show', self.UUID) != self.UUID

    def _login_problem(self, ctx):
        """Why devices could not log in to the hotspot, None if nothing is known against it."""
        answer = ctx.system.output(sys.executable, str(lauschkiste.common.paths.resource('hotspot', 'hotspot.py')),
                                   'check', '--device', self._device(ctx)[0])
        return answer.removeprefix('faulty: ') if answer.startswith('faulty: ') else None

    @staticmethod
    def _impossible(ctx, reason) -> SetupError:
        """A yes just given is not kept: every update would fail with it."""
        if not ctx.assume_yes:
            ctx.answers['autohotspot'] = False
        return SetupError(reason)

    def check(self, ctx):
        if not ctx.answer('autohotspot'):
            return ['the hotspot is still installed'] if self._to_remove(ctx) else []
        problem = self._login_problem(ctx)
        problems = [problem] if problem else []
        problems += [f'{path} is missing or outdated' for path, content in self._files(ctx).items()
                    if ctx.system.read(path) != content]
        if self._profile_problem(ctx):
            problems.append('the hotspot is not saved in NetworkManager or has other settings')
        problems += [f'{path} is from an earlier version' for path in self.OLD_FILES if ctx.system.exists(path)]
        if not ctx.system.unit_enabled(self.SERVICE):
            problems.append(f'{self.SERVICE} is not enabled')
        return problems

    def apply(self, ctx):
        system = ctx.system
        if not ctx.answer('autohotspot'):
            self.uninstall(system)
            return
        device, state = self._device(ctx)
        if state == 'unmanaged':
            raise self._impossible(ctx, f'NetworkManager does not manage {device} (is it in /etc/network/interfaces?)')
        if self._nmcli(ctx, '-g', 'WIFI-PROPERTIES.AP', 'device', 'show', device) == 'no':
            raise self._impossible(ctx, f'the WiFi adapter {device} cannot open a network of its own')
        problem = self._login_problem(ctx)
        if problem:
            raise self._impossible(ctx, f'{problem}. {self.FIRMWARE_HELP}')
        if any(system.exists(path) for path in self.OLD_FILES):
            system.run('systemctl', 'disable', '--now', self.OLD_TIMER, root=True, check=False)
            for path in self.OLD_FILES:
                system.remove(path, root=True)
        old = self._nmcli(ctx, '-g', 'connection.uuid', 'connection', 'show', self.PROFILE)
        if old and old != self.UUID:
            system.run('nmcli', 'connection', 'delete', 'uuid', old, root=True, check=False)
        for path, content in self._files(ctx).items():
            system.write(path, content, root=True, mode=0o755 if path == self.PROGRAM else 0o644)
        system.run('install', '-D', '-m', '600', '/dev/null', self.PROFILE_FILE, root=True)
        system.write(self.PROFILE_FILE, self._fill(ctx, 'hotspot.nmconnection'), root=True, mode=0o600)
        system.run('rm', '-f', self.PROFILE_COPY, root=True)
        system.run('nmcli', 'connection', 'reload', root=True)
        system.run('systemctl', 'daemon-reload', root=True)
        system.run('systemctl', 'enable', self.SERVICE, root=True)
        system.run('systemctl', 'restart', self.SERVICE, root=True)
        if not system.unit_enabled(self.SERVICE):
            raise SetupError(f'{self.SERVICE} could not be enabled')
        ctx.notes.append(f"Try the hotspot once while you are at home: `sudo lauschkiste-hotspot open`, connect a phone to "
                         f"'{ctx.answer('autohotspot_ssid')}' and open http://{ctx.answer('autohotspot_ip')}. "
                         "A restart brings the box back to your WiFi.")
