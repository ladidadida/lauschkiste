"""Optional features: Samba, phones over Bluetooth, kiosk mode, WiFi hotspot, audio outputs."""

import re
from typing import Dict

import click
import typer

import lauschkiste.common.cfghandler
import lauschkiste.common.paths
from lauschkiste_cli import plugin
from lauschkiste_cli.setup import samba
from lauschkiste_cli.setup.base import Question, Step
from lauschkiste_cli.setup.system import SetupError, StepSkipped


def _validate_samba_password(value):
    return None if len(value) >= samba.MIN_PASSWORD else f'The password needs at least {samba.MIN_PASSWORD} characters.'


class SambaStep(Step):
    name = 'samba'
    title = 'Samba share of the library'
    needs = ('system_setup',)
    questions = (
        Question('samba', 'Share the library (music and audiobooks) on the network via Samba (Windows/macOS file sharing)?',
                 default=False,
                 help='Not needed for uploading music: the web app can do that too.'),
    )

    def questions_for(self, ctx):
        if samba.has_user(ctx.system):
            return self.questions
        return (*self.questions, Question('samba_password', f'Samba password for {ctx.system.user} (at least '
                                          f'{samba.MIN_PASSWORD} characters)', kind='secret', default='',
                                          when=lambda answers: answers.get('samba'), validate=_validate_samba_password))

    def wanted(self, ctx):
        return bool(ctx.answer('samba'))

    def packages(self, ctx):
        return ['samba', 'samba-common-bin']

    def prepare(self, ctx):
        ctx.system.run('debconf-set-selections', root=True, input='samba-common samba-common/dhcp boolean false\n',
                       quiet=True, check=False)

    def _library_folder(self, ctx) -> str:
        return str(lauschkiste.common.paths.library_dir(ctx.load_config().getn('library', 'path', default=None)))

    def check(self, ctx):
        problems = []
        if samba.current_block(ctx.system) is None:
            problems.append('no Lauschkiste share in smb.conf')
        elif not samba.is_current(ctx.system, self._library_folder(ctx)):
            problems.append('the Lauschkiste share in smb.conf is outdated')
        if not samba.has_user(ctx.system):
            problems.append(f'no Samba user {ctx.system.user}')
        return problems

    def _ask_password(self, ctx) -> str:
        while True:
            password = typer.prompt(f'Samba password for {ctx.system.user} (at least {samba.MIN_PASSWORD} characters)',
                                    hide_input=True, confirmation_prompt=True)
            if len(password) >= samba.MIN_PASSWORD:
                return password
            typer.echo(f'The password needs at least {samba.MIN_PASSWORD} characters.')

    def apply(self, ctx):
        if not samba.has_user(ctx.system):
            password = ctx.answer('samba_password')
            if not password and ctx.assume_yes:
                raise StepSkipped("choosing the Samba password is interactive; run 'lauschctl setup samba' later "
                                  "or set it in the web app")
            samba.set_password(ctx.system, password or self._ask_password(ctx))
        samba.share(ctx.system, self._library_folder(ctx))
        plugin.add_to_config(ctx.config_path, ['samba'])


class BluetoothStep(Step):
    name = 'bluetooth'
    title = 'Phones play over Bluetooth'
    needs = ('system_setup',)
    questions = (
        Question('phone_audio', 'Use the box as a Bluetooth loudspeaker for phones?', default=False,
                 help='For apps that only play on the phone. Which phone may play is chosen in the web app.'),
    )
    PLUGIN = 'phone_audio'
    SERVICE = 'bluetooth.service'
    WIREPLUMBER = '~/.config/wireplumber/wireplumber.conf.d/50-lauschkiste-bluetooth.conf'
    #: A box has no login on a screen, plays no calls, and several codecs make some phones switch back and forth
    WIREPLUMBER_CONF = (
        'wireplumber.profiles = {\n  main = {\n    monitor.bluez.seat-monitoring = disabled\n'
        '    lauschkiste = required\n  }\n}\n'
        'wireplumber.components = [\n'
        '  { name = lauschkiste-phone.lua, type = script/lua, provides = lauschkiste.phone }\n'
        # only wanted: an error in the script does not stop the sound server
        '  { type = virtual, provides = lauschkiste, wants = [ lauschkiste.phone ] }\n]\n'
        'monitor.bluez.properties = {\n  bluez5.roles = [ a2dp_sink a2dp_source ]\n  bluez5.codecs = [ sbc ]\n}\n')
    WIREPLUMBER_SCRIPT = '~/.local/share/wireplumber/scripts/lauschkiste-phone.lua'
    #: A phone must not be heard before the plugin lets it through
    WIREPLUMBER_SCRIPT_LUA = (
        '-- Phones start muted; the Lauschkiste plugin phone_audio lets the one through that may play\n'
        'SimpleEventHook {\n'
        '  name = "lauschkiste/mute-phone",\n'
        '  after = "node/restore-stream",\n'
        '  interests = {\n'
        '    EventInterest {\n'
        '      Constraint { "event.type", "=", "node-added" },\n'
        '      Constraint { "media.class", "matches", "Stream/Output/Audio*" },\n'
        '      Constraint { "node.name", "matches", "bluez_input.*" },\n'
        '    },\n'
        '  },\n'
        '  execute = function (event)\n'
        '    event:get_subject ():set_param ("Props", Pod.Object {\n'
        '      "Spa:Pod:Object:Param:Props", "Props", mute = true\n'
        '    })\n'
        '  end\n'
        '}:register ()\n')
    #: WirePlumber 0.4 (Raspberry Pi OS 12) is configured in Lua and has no event hooks
    WIREPLUMBER_04_CONFIG = '/usr/share/wireplumber/bluetooth.lua.d'
    WIREPLUMBER_04 = '~/.config/wireplumber/bluetooth.lua.d/51-lauschkiste-bluetooth.lua'
    WIREPLUMBER_04_LUA = (
        'bluez_monitor.properties["with-logind"] = false\n'
        'bluez_monitor.properties["bluez5.roles"] = "[ a2dp_sink a2dp_source ]"\n'
        'bluez_monitor.properties["bluez5.codecs"] = "[ sbc ]"\n'
        'load_script("lauschkiste-phone.lua")\n')
    #: It ends when a script it should load is missing, so the script is written first and removed last
    WIREPLUMBER_04_SCRIPT = '~/.config/wireplumber/scripts/lauschkiste-phone.lua'
    WIREPLUMBER_04_SCRIPT_LUA = (
        '-- Phones start muted; the Lauschkiste plugin phone_audio lets the one through that may play\n'
        'phones = ObjectManager {\n'
        '  Interest {\n'
        '    type = "node",\n'
        '    Constraint { "media.class", "matches", "Stream/Output/Audio*", type = "pw-global" },\n'
        '    Constraint { "node.name", "matches", "bluez_input.*" },\n'
        '  },\n'
        '}\n'
        'phones:connect("object-added", function (_, node)\n'
        '  node:set_param("Props", Pod.Object {\n'
        '    "Spa:Pod:Object:Param:Props", "Props", mute = true\n'
        '  })\n'
        'end)\n'
        'phones:activate()\n')
    #: Realtime priority for the sound server; without the nice limit PipeWire asks rtkit instead, which is not there
    REALTIME = '/etc/systemd/system/user@.service.d/50-lauschkiste-realtime.conf'
    REALTIME_CONF = '[Service]\nLimitRTPRIO=95\nLimitNICE=-19\n'
    #: On Raspberry Pi OS 12 the login (pam_limits) resets the limits of the service, so they are set there as well
    LOGIN_LIMITS = '/etc/security/limits.d/50-lauschkiste-realtime.conf'

    def relevant(self, ctx):
        return ctx.system.is_debian() and ctx.system.exists('/sys/class/bluetooth')

    def wanted(self, ctx):
        return bool(ctx.answer('phone_audio'))

    def packages(self, ctx):
        return ['bluez', 'libspa-0.2-bluetooth', 'rfkill']

    def _login_limits(self, ctx) -> str:
        return f'{ctx.system.user} - rtprio 95\n{ctx.system.user} - nice -19\n'

    def _wireplumber_files(self, ctx) -> Dict[str, str]:
        if ctx.system.exists(self.WIREPLUMBER_04_CONFIG):
            return {self.WIREPLUMBER_04_SCRIPT: self.WIREPLUMBER_04_SCRIPT_LUA,
                    self.WIREPLUMBER_04: self.WIREPLUMBER_04_LUA}
        return {self.WIREPLUMBER_SCRIPT: self.WIREPLUMBER_SCRIPT_LUA, self.WIREPLUMBER: self.WIREPLUMBER_CONF}

    def _blocked(self, ctx) -> bool:
        switches = ctx.system.path('/sys/class/rfkill').glob('rfkill*')
        return any((switch / 'type').read_text().strip() == 'bluetooth' and (switch / 'soft').read_text().strip() == '1'
                   for switch in switches)

    def check(self, ctx):
        system = ctx.system
        files = {**self._wireplumber_files(ctx), self.REALTIME: self.REALTIME_CONF,
                 self.LOGIN_LIMITS: self._login_limits(ctx)}
        problems = [f'{path} is missing or outdated' for path, content in files.items() if system.read(path) != content]
        if not system.unit_enabled(self.SERVICE):
            problems.append(f'{self.SERVICE} is not enabled')
        if self._blocked(ctx):
            problems.append('Bluetooth is blocked')
        if self.PLUGIN not in ctx.enabled_plugins():
            problems.append(f'the plugin {self.PLUGIN} is not enabled')
        return problems

    def apply(self, ctx):
        system = ctx.system
        if system.read(self.REALTIME) != self.REALTIME_CONF:
            system.write(self.REALTIME, self.REALTIME_CONF, root=True)
            system.run('systemctl', 'daemon-reload', root=True)
        system.write(self.LOGIN_LIMITS, self._login_limits(ctx), root=True)
        files = self._wireplumber_files(ctx)
        for path in (self.WIREPLUMBER, self.WIREPLUMBER_SCRIPT, self.WIREPLUMBER_04, self.WIREPLUMBER_04_SCRIPT):
            if path not in files and system.exists(path):
                system.remove(path)
        for path, content in files.items():
            system.write(path, content)
        if self._blocked(ctx):
            system.run('rfkill', 'unblock', 'bluetooth', root=True)
        system.run('systemctl', 'enable', '--now', self.SERVICE, root=True)
        plugin.add_to_config(ctx.config_path, [self.PLUGIN])
        ctx.notes.append('Restart the box, then pair a phone in the web app (Settings, Playback).')


class KioskStep(Step):
    name = 'kiosk'
    title = 'Kiosk mode (web app on an attached screen)'
    needs = ('system_setup', 'screen')
    questions = (
        Question('kiosk', 'Show the web app full-screen on an attached display after boot?', default=False,
                 help='Installs a minimal X server, openbox and Chromium, not a full desktop.'),
    )
    MARKER = '## Lauschkiste Kiosk Mode'
    BASHRC = '~/.bashrc'
    AUTOSTART = '/etc/xdg/openbox/autostart'
    AUTOLOGIN = '/etc/systemd/system/getty@tty1.service.d/autologin.conf'
    LOADING = '/etc/xdg/openbox/lauschkiste-loading.html'

    def relevant(self, ctx):
        return ctx.system.architecture() != 'armv6' and ctx.system.is_debian()

    def wanted(self, ctx):
        return bool(ctx.answer('kiosk'))

    def _chromium(self, ctx):
        """Debian 13 (Trixie) and newer call the package ``chromium``; Raspberry Pi OS up to Bookworm ``chromium-browser``."""
        text = ctx.system.read('/etc/os-release') or ''
        codename = re.search(r'^VERSION_CODENAME=(\S+)', text, re.MULTILINE)
        old = codename is not None and codename.group(1) in ('bullseye', 'bookworm')
        return 'chromium-browser' if old and ctx.system.architecture() != 'x86_64' else 'chromium'

    def _update_check_file(self, ctx):
        if self._chromium(ctx) == 'chromium':
            return '/etc/chromium.d/01-disable-update-check'
        return '/etc/chromium-browser/customizations/01-disable-update-check'

    def packages(self, ctx):
        return ['xserver-xorg', 'x11-xserver-utils', 'xinit', 'openbox', self._chromium(ctx)]

    STARTX = '[[ -z $DISPLAY && $XDG_VTNR -eq 1 ]] && startx -- -nocursor'

    def _loading_page(self, ctx) -> str:
        port = ctx.load_config().getn('api', 'port', default=5556)
        return (
            '<!doctype html><meta charset="utf-8"><title>Lauschkiste</title>\n'
            '<style>body{margin:0;height:100vh;display:grid;place-items:center;background:#111;color:#eee;'
            'font:600 2.5rem sans-serif}</style>\n<p>Lauschkiste &hellip;</p>\n'
            f'<script>const target = "http://localhost:{port}/";\n'
            '(function wait() {\n'
            '  fetch(target, {mode: "no-cors"}).then(() => location.replace(target + "kiosk/"),\n'
            '    () => setTimeout(wait, 1000));\n'
            '})();</script>\n')

    def _autostart(self, ctx) -> str:
        return (
            'xset s off\n'
            'xset s noblank\n'
            'xset -dpms\n'
            "sed -i 's/\"exited_cleanly\":false/\"exited_cleanly\":true/' ~/.config/chromium/'Local State'\n"
            "sed -i 's/\"exited_cleanly\":false/\"exited_cleanly\":true/; "
            "s/\"exit_type\":\"[^\"]\\+\"/\"exit_type\":\"Normal\"/' ~/.config/chromium/Default/Preferences\n"
            f'{self._chromium(ctx)} file://{self.LOADING} --disable-infobars --disable-pinch --disable-translate '
            '--kiosk --noerrdialogs --no-first-run')

    def check(self, ctx):
        system = ctx.system
        expected = {self.BASHRC: self.STARTX, self.AUTOSTART: self._autostart(ctx)}
        problems = [f'{path} is not set up' if system.read_marked(path, self.MARKER) is None
                    else f'{path} is outdated' for path, block in expected.items()
                    if system.read_marked(path, self.MARKER) != block]
        if self.MARKER not in (system.read(self._update_check_file(ctx)) or ''):
            problems.append(f'{self._update_check_file(ctx)} is not set up')
        if system.read(self.LOADING) != self._loading_page(ctx):
            problems.append(f'{self.LOADING} is not set up')
        if ctx.provides('autologin') and not system.exists(self.AUTOLOGIN):
            problems.append('console autologin is not enabled')
        return problems

    def apply(self, ctx):
        system = ctx.system
        system.replace_marked(self.BASHRC, self.MARKER, self.STARTX)
        system.replace_marked(self.AUTOSTART, self.MARKER, self._autostart(ctx), root=True)
        system.write(self.LOADING, self._loading_page(ctx), root=True)
        system.write(self._update_check_file(ctx),
                     f'{self.MARKER}\nCHROMIUM_FLAGS="${{CHROMIUM_FLAGS}} --check-for-update-interval=31536000"\n',
                     root=True)
        if ctx.provides('autologin') and not system.exists(self.AUTOLOGIN):
            if system.exists('/usr/bin/raspi-config'):
                system.run('raspi-config', 'nonint', 'do_boot_behaviour', 'B2', root=True)
            else:
                system.write(self.AUTOLOGIN, '[Service]\nExecStart=\n'
                             f'ExecStart=-/sbin/agetty --autologin {system.user} --noclear %I $TERM\n', root=True)
                system.run('systemctl', 'daemon-reload', root=True)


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


def _detected_hat(ctx):
    try:
        from lauschkiste_plugin_device_raspberry_pi import hat
    except ImportError:
        return None
    return hat.read_hat(ctx.system.read)


class AudioStep(Step):
    name = 'audio'
    title = 'Audio outputs'
    interactive = True
    questions = (
        Question('audio', 'Choose the audio outputs now (otherwise the system default output is used)?',
                 default=False, help='A second output (e.g. Bluetooth headphones) can be switched to in the web app.'),
    )

    def wanted(self, ctx):
        return bool(ctx.answer('audio'))

    def check(self, ctx):
        cfg = ctx.load_config()
        if not cfg.getn('volume', 'outputs', 'primary', 'pulse_sink_name', default=None):
            return ['no primary audio output chosen']
        return []

    @staticmethod
    def _label(description, card, hat):
        """PipeWire describes every sound card as "Built-in Audio"; use the HAT or card name instead."""
        if not description.startswith('Built-in Audio') or not card:
            return description
        if hat and hat.vendor.lower().replace(' ', '') in card.lower().replace('_', ''):
            return hat.label
        return card.removeprefix('snd_rpi_').replace('_', ' ')

    def _sinks(self, ctx):
        import pulsectl
        hat = _detected_hat(ctx)
        try:
            with pulsectl.Pulse('lauschkiste-setup') as pulse:
                return [(sink.name, self._label(sink.description, sink.proplist.get('alsa.card_name', ''), hat))
                        for sink in pulse.sink_list()]
        except pulsectl.PulseError as error:
            raise SetupError(f'no PulseAudio/PipeWire server reachable: {error}') from None

    def apply(self, ctx):
        if ctx.assume_yes:
            raise StepSkipped("choosing the outputs is interactive; run 'lauschctl setup audio' later")
        sinks = self._sinks(ctx)
        if not sinks:
            raise SetupError('the sound server reports no audio outputs')
        for index, (name, description) in enumerate(sinks):
            typer.echo(f"{index:2d}: {description}  ({name})")
        primary = typer.prompt('Primary output', default=0, type=click.IntRange(0, len(sinks) - 1))
        secondary = -1
        if len(sinks) > 1:
            secondary = typer.prompt('Secondary output (-1: none)', default=-1,
                                     type=click.IntRange(-1, len(sinks) - 1))
        outputs = {'primary': {'alias': sinks[primary][1], 'volume_limit': 100, 'pulse_sink_name': sinks[primary][0]}}
        if secondary >= 0:
            outputs['secondary'] = {'alias': sinks[secondary][1], 'volume_limit': 100,
                                    'pulse_sink_name': sinks[secondary][0]}
        cfg = ctx.load_config()
        cfg.setn('volume', 'outputs', value=outputs)
        lauschkiste.common.cfghandler.write_yaml(cfg, str(ctx.config_path))
