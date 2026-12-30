"""The box as a Bluetooth loudspeaker for phones."""

from typing import Dict

from lauschkiste_cli import plugin
from lauschkiste_cli.setup.base import Question, Step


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
