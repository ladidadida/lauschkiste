"""Kiosk mode: the web app on the box's own screen."""

import re

from lauschkiste_cli.setup.base import Question, Step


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
