"""A WiFi hotspot of the box where no known network is in reach."""

import re

import lauschkiste.common.paths
from lauschkiste_cli.setup.base import Question, Step
from lauschkiste_cli.setup.system import SetupError


def _validate_ssid(value):
    return None if 1 <= len(value) <= 32 else 'The SSID must have 1 to 32 characters.'


def _validate_password(value):
    return None if 8 <= len(value) <= 63 else 'The password must have 8 to 63 characters.'


def _validate_ip(value):
    return None if re.fullmatch(r'(\d{1,3}\.){3}\d{1,3}', value) else 'Please enter an IPv4 address like 10.0.0.1.'


class AutohotspotStep(Step):
    name = 'autohotspot'
    title = 'WiFi hotspot when no known WiFi is in range'
    needs = ('system_setup',)
    questions = (
        Question('autohotspot', 'Open a WiFi hotspot when no known WiFi is in range?', default=False,
                 help='This changes how the box uses the network: if no known WiFi is found (also after a reboot, or when '
                      'the WiFi is away) it opens its own network and is reachable only there.'),
        Question('autohotspot_ssid', 'Hotspot name (SSID)', kind='text', validate=_validate_ssid,
                 default=lambda ctx: f"Lauschkiste_{ctx.system.output('hostname')}"[:32],
                 when=lambda a: a.get('autohotspot')),
        Question('autohotspot_password', 'Hotspot password', kind='text', default='PlayItLoud!',
                 validate=_validate_password, when=lambda a: a.get('autohotspot')),
        Question('autohotspot_ip', 'Hotspot IP address', kind='text', default='10.0.0.1',
                 validate=_validate_ip, when=lambda a: a.get('autohotspot')),
    )
    PROFILE = 'Lauschkiste_Hotspot'
    SCRIPT = '/usr/bin/autohotspot'
    SERVICE = 'autohotspot.service'
    TIMER = 'autohotspot.timer'
    INTERFACES = '/etc/network/interfaces'

    def relevant(self, ctx):
        return ctx.system.unit_enabled('NetworkManager.service')

    def wanted(self, ctx):
        return bool(ctx.answer('autohotspot'))

    def packages(self, ctx):
        return ['iw']

    def _interface(self, ctx) -> str:
        match = re.search(r'Interface\s+(\S+)', ctx.system.output('iw', 'dev'))
        return match.group(1) if match else 'wlan0'

    def _files(self, ctx) -> dict:
        def template(name):
            return lauschkiste.common.paths.resource('autohotspot', 'NetworkManager', name).read_text()

        ip = ctx.answer('autohotspot_ip')
        values = {
            'WIFI_INTERFACE': self._interface(ctx),
            'AUTOHOTSPOT_PROFILE': self.PROFILE,
            'AUTOHOTSPOT_SSID': ctx.answer('autohotspot_ssid'),
            'AUTOHOTSPOT_PASSWORD': ctx.answer('autohotspot_password'),
            'AUTOHOTSPOT_IP': ip,
            'IP_WITHOUT_LAST_SEGMENT': ip.rsplit('.', 1)[0],
            'AUTOHOTSPOT_TIMER_NAME': self.TIMER,
            'AUTOHOTSPOT_SCRIPT': self.SCRIPT,
            'AUTOHOTSPOT_SERVICE': self.SERVICE,
        }

        def fill(text):
            return re.sub(r'%%(\w+)%%', lambda m: str(values[m.group(1)]), text)

        return {
            self.SCRIPT: fill(template('autohotspot')),
            f'/etc/systemd/system/{self.SERVICE}': fill(template('autohotspot.service')),
            f'/etc/systemd/system/{self.TIMER}': fill(template('autohotspot.timer')),
        }

    def check(self, ctx):
        problems = [f'{path} is missing or outdated' for path, content in self._files(ctx).items()
                    if ctx.system.read(path) != content]
        if not ctx.system.unit_enabled(self.TIMER):
            problems.append(f'{self.TIMER} is not enabled')
        return problems

    def apply(self, ctx):
        system = ctx.system
        if system.read(self.INTERFACES) and not system.exists(self.INTERFACES + '.orig'):
            system.write(self.INTERFACES + '.orig', system.read(self.INTERFACES) or '', root=True)
        system.write(self.INTERFACES, '', root=True)
        for path, content in self._files(ctx).items():
            system.write(path, content, root=True, mode=0o755 if path == self.SCRIPT else 0o644)
        system.run('systemctl', 'daemon-reload', root=True)
        system.run('systemctl', 'unmask', self.SERVICE, self.TIMER, root=True)
        system.run('systemctl', 'disable', self.SERVICE, root=True, check=False)
        system.run('systemctl', 'enable', self.TIMER, root=True)
        if not system.unit_enabled(self.TIMER):
            raise SetupError(f'{self.TIMER} could not be enabled')
