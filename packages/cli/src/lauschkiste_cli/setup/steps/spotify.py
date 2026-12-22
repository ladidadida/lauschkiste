"""Spotify: the receiver program of the spotify plugin."""

import typer

from lauschkiste_cli.setup import spotify
from lauschkiste_cli.setup.base import Question, Step


class SpotifyStep(Step):
    name = 'spotify'
    title = 'Spotify'
    questions = (
        Question('spotify', 'Play Spotify on the box (needs a Spotify Premium account)?',
                 default=lambda ctx: 'spotify' in ctx.enabled_plugins(),
                 help='Downloads go-librespot (MIT licence, github.com/devgianlu/go-librespot) from GitHub and checks '
                      'it against a checksum. The box then shows up as a speaker in the Spotify app.'),
    )

    def relevant(self, ctx):
        return bool(spotify.variants(ctx.system))

    def wanted(self, ctx):
        return bool(ctx.answer('spotify'))

    def check(self, ctx):
        if spotify.current():
            return []
        return ['the Spotify receiver (go-librespot) is not installed' if not spotify.binary_path().is_file()
                else f'the Spotify receiver is not version {spotify.VERSION}']

    def apply(self, ctx):
        if not spotify.current():
            typer.echo(f"    downloading go-librespot {spotify.VERSION}")
            variant = spotify.install(ctx.system)
            typer.echo(f"    installed go-librespot ({variant})")
        ctx.notes.append("Spotify: open the Spotify app on a phone in the same network and choose 'Lauschkiste' as the "
                         "speaker once; the box remembers the login.")
