# Playing from a phone (Bluetooth)

Some content only plays in the app of its provider. The case that started this: **audiobooks of the Onleihe**
(the library lending service). The goal: the box is the loudspeaker of a phone, and **the web app decides which
phone may play**. While a phone plays, the box behaves like a player: it shows what plays and its buttons work.

## Why not the Onleihe itself

- The Onleihe has **no public interface** for audio; only the player in its own app plays the titles.
- Titles are protected by **DRM**. Taking the audio out of the app means circumventing it, which German copyright
  law forbids (§ 95a UrhG) even for lent media. Lauschkiste does not do that, and no plugin of it should.
- What is allowed and works with every app: the phone plays, **the box is only the speaker**.

Bluetooth (A2DP) is the only way that takes any app on Android and iOS. AirPlay, Google Cast, Spotify Connect and
DLNA each need an app that offers them; they could later become further sources with the same hand-over.

## Results of the trial

Pi Zero W, Raspbian 13, BlueZ 5.82, PipeWire 1.4.2, WirePlumber 0.5.8, MAX98357A, Pixel 7 Pro:

| Checked | Result |
| --- | --- |
| Pairing without PIN | works |
| Sound of a music app, ARD Sounds and Audible, switching between them | works |
| Processor load while playing | about 60 % in total, without realtime priority; memory is no problem (about 275 MB free) |
| Codec | with all codecs offered, the connection changed between Opus and aptX HD about every two seconds and the sound broke off; **with SBC only it is stable** |
| Dropouts | 12 missed buffers in 20 s; **none with realtime priority** for the sound threads. A larger buffer (2048) made the Bluetooth input worse |
| Title, artist, duration, position | arrive; album too with the music app |
| Pause and play from the box | work (tested with ARD Sounds) |
| Volume | the keys of the phone change the loudness |

Pairing, waiting while the box plays and taking over also work on a Pi Zero W with Raspbian 12 (WirePlumber 0.4).

Not tested: the Onleihe app, an hour without a break, two phones, an iPhone.

## Which phone plays

One phone at a time is connected. The choice is made on the box, in the web app, and has three forms:

| Choice | Behaviour |
| --- | --- |
| **A certain phone** | only this one can connect; the others are refused, also when they try by themselves |
| **Automatic** (default) | the first paired phone that connects gets the box and keeps it until it disconnects |
| **Off** | no phone can connect; opening the pairing changes the choice to automatic |

The choice survives a restart. Switching from phone A to phone B:

1. The box connects B while A keeps playing.
2. If B cannot be reached (out of range, Bluetooth off), A stays and the web app says so.
3. Otherwise A is disconnected (it pauses by itself), and B is the chosen phone. B does not start by itself: whoever holds
   the phone presses play there, or play in the web app.

How the box enforces it: the plugin runs the BlueZ agent all the time, and paired phones are **not** marked as
trusted. BlueZ then asks the agent for every incoming connection, and the agent only accepts the phone the choice
allows. As a second line of defence the plugin disconnects a phone that is connected although the choice does not
allow it.

After a start the box connects the phone that had it last. A phone that pairs gets the box: it replaces the chosen one, or
the one that is connected in automatic mode.

### In the web app

In the player, behind the phone symbol, and in the settings under playback:

```text
+--------------------------------------+
|  Phone as source                     |
|  (•) Mum's Pixel     playing         |
|  ( ) Dad's phone     not connected   |
|  ( ) Automatic                       |
|  ( ) Off                             |
|                                      |
|  [ Pair a phone ]                    |
+--------------------------------------+
```

- In the settings phones can also be renamed ("Mum's Pixel") and removed.
- While the box connects, the entry shows it; a failure is shown at the entry and the old choice comes back.
- **Pair a phone** opens the box for two minutes, with a countdown and a button to close it early.
- While a phone plays, the player shows title, artist and position and "From phone: Mum's Pixel". Seeking,
  shuffle and the queue are not offered, because the phone does not offer them reliably.

### Actions and state

| Action or query | Meaning |
| --- | --- |
| `phone_audio.get_status` | choice, phones (id, name, connected, connecting, playing), a phone that could not be reached, seconds left for pairing |
| `phone_audio.select(phone)` | id of a phone, `auto` or `off`; also usable on a card ("Dad's phone") |
| `phone_audio.play` | switch from what the box plays to the connected phone |
| `phone_audio.pair(minutes=2)`, `phone_audio.stop_pairing` | open and close the pairing window |
| `phone_audio.rename(phone, name)`, `phone_audio.forget(phone)` | manage the phones |

Every change is published (`phone_audio.changed`), so all open web apps show the same choice.

## Design

### 1. System: `lauschctl setup bluetooth`

- Enable `bluetooth.service` and lift the rfkill block. The option "Also switch Bluetooth off" of the boot step
  does the opposite; it is ignored when phones are wanted.
- WirePlumber (user configuration): `monitor.bluez.seat-monitoring = disabled` (a box has no login on a screen),
  `bluez5.roles = [ a2dp_sink a2dp_source ]` (phones play here, headphones stay possible, no calls),
  `bluez5.codecs = [ sbc ]`.
- A WirePlumber script (`lauschkiste-phone.lua`) mutes the sound of every phone when it appears, before it reaches the
  loudspeaker. It is only *wanted*, so an error in it does not stop the sound server.
- WirePlumber 0.4 (Raspberry Pi OS 12) ignores these files; it gets the same settings and script in Lua
  (`bluetooth.lua.d`).
- Realtime priority for the user's services: a drop-in for `user@.service` with `LimitRTPRIO` and `LimitNICE`, as
  Raspberry Pi OS Lite allows neither and has no rtkit. Both are needed: when PipeWire may not set its nice level, it asks
  rtkit for everything. On Raspberry Pi OS 12 the login resets the limits, so they are also in
  `/etc/security/limits.d`. Takes effect after a restart.

### 2. Plugin `phone_audio`

`bluez.py` talks to BlueZ over D-Bus with `jeepney` (pure Python, nothing to compile on a Pi Zero): one thread reads the
connection, keeps a mirror of the objects of BlueZ and answers the agent's questions; it never waits for BlueZ itself.
`__init__.py` holds the choice and the pairing window; its watch thread compares them with the mirror after every change
(and every second while something plays), connecting runs in a worker. The names are the aliases BlueZ keeps.
It watches `MediaTransport1` (a phone sends sound or not) and `MediaPlayer1` (what plays).

Pairing has no PIN, so the window is the only moment a stranger in range could pair: it closes after the time or
the first new phone, and a new phone appears in the web app at once.

### 3. Player backend `phone`

Registered at `player.backends`, active while a phone sends sound. Play, pause, next and previous go to the phone
over AVRCP. A phone that sends sound without saying that it plays counts as playing only after five seconds, so the sound of a
notification changes nothing. The plugin (`sound.py`) lets the sound of the phone through once the phone has the
player, and mutes it when it is told to stop. It has no content of its own, so cards never select it as the backend for
music.

| Event | What happens |
| --- | --- |
| The phone starts while the box is silent or paused | the phone gets the player and plays |
| A phone connects while the box plays | the box plays on; a sound (`connect_sound`) tells about the phone, the player page offers to switch |
| The phone starts while the box plays | it stays muted and is paused; if it goes on after five seconds it is disconnected |
| Someone switches (`phone_audio.play`) | the box pauses its own playback, the phone is told to play |
| The phone is silent for five minutes or gone | the player shows the box's own content again, paused; it does **not** go on by itself |
| A card is placed while the phone plays | the phone is paused, the card plays |
| [Time limits](../en/using/time-limits.md) or the sleep timer end playback | the phone is paused; if it goes on after five seconds it is disconnected |
| The choice changes while the phone plays | see above; the box's own playback is not touched |

**Volume:** the phone turns its own stream up and down, the volume and maximum of the box apply after that. So the
phone can be quieter than the box allows, but not louder.

## Decisions

1. **Automatic** is the default, so a box with one phone needs no choice.
2. A chosen phone stays chosen until someone changes it, also when it is away for days.
3. Everyone who can open the web app can change the choice, like all other functions of the player.
4. A phone never interrupts what the box plays; someone has to switch in the web app. A silent box is free for the phone.
