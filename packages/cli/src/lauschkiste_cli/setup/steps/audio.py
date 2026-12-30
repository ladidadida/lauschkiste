"""The sound server and the audio outputs."""

import click
import typer

import lauschkiste.common.config
from lauschkiste_cli.setup.base import Question, Step
from lauschkiste_cli.setup.system import SetupError, StepSkipped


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
        lauschkiste.common.config.write_yaml(cfg, str(ctx.config_path))
