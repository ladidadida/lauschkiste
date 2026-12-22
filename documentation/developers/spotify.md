# Spotify

The plugin `spotify` (package `lauschkiste-plugins`) plays Spotify on the box. Spotify needs a **Premium** account and
its audio cannot be decoded by anything but Spotify's own protocol, so the box does not decode anything itself: it runs
a Spotify Connect receiver, [go-librespot](https://github.com/devgianlu/go-librespot), as a child process. The box
shows up in the Spotify app as a speaker ("Lauschkiste"), and cards start content through the receiver's local
interface.

Status: implemented. Checked against the go-librespot v0.10.8 API specification, and the download, config and API
calls were tried with the real x86_64 program on a PC. **Not yet tried on a Raspberry Pi, with a Spotify account or
with sound** (that needs a phone and a Premium account).

## Installing: `lauschctl setup spotify`

The setup step (`packages/cli/src/lauschkiste_cli/setup/spotify.py`) asks whether to play Spotify and then:

- picks the build for the machine (`x86_64`, `arm64`, or `armv6_rpi` then `armv6` on 32 bit ARM, the Pi Zero's
  ARMv6 included; on other 32 bit boards the other build is tried when the first one does not start),
- downloads it from the GitHub release of the **pinned version**, compares the SHA-256 with the one in the code (a
  mismatch installs nothing) and puts the program at `$LAUSCHKISTE_HOME/bin/go-librespot` (no root needed; the plugin
  looks there before the PATH),
- checks that it starts (a missing `libasound2` shows here), and enables the plugin.

`lauschctl update` runs the step again, so raising `VERSION` and the digests in `setup/spotify.py` rolls out a new
receiver. To update: copy the `digest` of each archive from the GitHub release page.

## How it fits in

- The plugin registers the backend `spotify` at `player.backends`. Content with `provider: spotify` goes to it, and the
  player switches the active backend, as it does for any provider. Transport and volume go to the active backend, so the
  box's buttons work during Spotify playback.
- A card starts something with the existing action `player.play_album` and `provider: spotify`,
  `content_uri: spotify:playlist:<id>` (also `spotify:album:`, `spotify:show:`, `spotify:artist:`;
  `player.play_single` takes a `spotify:track:` address). No new action was needed.
- `process.py` writes `settings/spotify/config.yml` (JSON, which is YAML) and keeps the
  receiver running: a missing program is reported by `GET /api/v1/spotify/status` (`installed: false`), a program that
  ends is started again after five seconds.
- The control interface listens on `127.0.0.1:<api_port>` only. `client.py` calls it; `backend.py` polls `/status` once a
  second **while the backend is active** and turns it into the raw status the player module understands.

## Receiver interface used

| Call | For |
| --- | --- |
| `GET /status` | state, track (uri, name, artists, album, cover, position and duration in ms), volume, shuffle, repeat |
| `POST /player/play` `{uri, paused}` | start a playlist, album, show or track |
| `POST /player/resume`, `/player/pause`, `/player/next`, `/player/prev` | transport |
| `POST /player/seek` `{position}` (ms) | seek |
| `POST /player/volume` `{volume}` (0 to `volume_steps`, 100 here) | volume |
| `POST /player/shuffle_context`, `/player/repeat_context` | shuffle, repeat |

## Library, Music: the Spotify source

`source.py` registers `spotify` at `library.sources`, so the Albums list of Library, Music shows a **Spotify** filter
chip (once more than one source has items) with the account's playlists and saved albums, with their covers. A click
opens the tracks (names, artists, durations, covers; the receiver lists them when `metadata.enabled`, which the
generated config switches on, limited to 300 tracks), the play button starts the whole playlist or album
(`player.play_album`, `provider: spotify`), and "assign to card" stores the same action. The lists come from the
receiver (`GET /library/playlists`, `/library/albums`, `/context/tracks`), so no Spotify developer app or web API
login is involved. The list is kept for a minute; `library.refresh` clears it. Not listed: Liked Songs, podcasts
and followed artists. A single track plays alone (the song list's play button), not "from here on".

Without a session the source shows one item, "Connect Spotify", telling to choose the box as the speaker in the
Spotify app; playing it answers 409 `spotify_not_connected`.

## Login

The receiver is discoverable (zeroconf). Open the Spotify app on a phone in the same network, choose the box as the
speaker once; with `persist_credentials` go-librespot keeps the login in `settings/spotify/state.json`, so cards work
after a restart without the phone. No password is stored by Lauschkiste. Until that has happened once, a card answers
409 `spotify_not_connected` (the receiver itself would accept the request and do nothing). The configuration also turns
autoplay off (nothing plays on after the playlist) and applies `initial_volume` at every start.

## Settings

`binary`, `device_name`, `bitrate` (96, 160, 320), `initial_volume`, `audio_backend` (`alsa` or `pulseaudio`, which
includes PipeWire), `audio_device`, `api_port`. A change restarts the receiver.

## Not supported

Downloads and offline play (`cache.providers` is not used), file queues (`play_files`, `play_folder`) and "stop after
current" answer 501. The active Spotify context is exposed as a queue and the queue button can jump to any track.
Playlist positions are saved on the box in `settings/spotify/positions.json` and restored when that playlist is started
again; they are shared by cards for the same playlist.

## Open points

- Run it on the Pi Zero W: CPU, memory, stutter (an ARMv6 build exists, but nobody has measured it); which of the two
  ARMv6 builds starts there.
- Quiet hours and the daily limit must stop Spotify as well; check that they go through the active backend.
- Browsing playlists in the web app (`library.sources`): phase 2. go-librespot itself offers `GET /library/playlists`,
  `/library/albums` and `/search/*` on its local interface, so the Spotify Web API and an OAuth login are not needed.
  Until then
  a card needs the Spotify address pasted in (share, copy link, `spotify:playlist:<id>` or the `open.spotify.com` link).
- User documentation in `documentation/en` and `documentation/de`.
