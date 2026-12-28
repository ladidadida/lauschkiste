# Playing from a phone (Bluetooth)

Status: draft. The trial on a Pi Zero W worked; nothing is implemented yet.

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

Not tested: the Onleihe app, an hour without a break, reconnecting, two phones, an iPhone, and the settings below
after a restart.

## Which phone plays

One phone at a time is connected. The choice is made on the box, in the web app, and has three forms:

| Choice | Behaviour |
| --- | --- |
| **A certain phone** | only this one can connect; the others are refused, also when they try by themselves |
| **Automatic** (default) | the first paired phone that connects gets the box and keeps it until it disconnects |
| **Off** | no phone can connect; pairing is closed |

The choice survives a restart. Switching from phone A to phone B:

1. The box connects B while A keeps playing.
2. If B cannot be reached (out of range, Bluetooth off), A stays and the web app says so.
3. Otherwise A is paused and disconnected, and B is the chosen phone. B does not start by itself: whoever holds
   the phone presses play there, or play in the web app.

How the box enforces it: the plugin runs the BlueZ agent all the time, and paired phones are **not** marked as
trusted. BlueZ then asks the agent for every incoming connection, and the agent only accepts the phone the choice
allows. As a second line of defence the plugin disconnects a phone that is connected although the choice does not
allow it.

If connecting B while A plays is too much for the Zero, A is disconnected first and connected again when B fails.

### In the web app

On the player page, next to the output, whenever a phone is paired:

```text
+--------------------------------------+
|  Playing from                        |
|  (•) Mum's Pixel     playing         |
|  ( ) Dad's phone     not connected   |
|  ( ) Automatic                       |
|  ( ) Off                             |
|                                      |
|  [ Pair a phone ]                    |
+--------------------------------------+
```

- The same block is in the settings; there phones can also be renamed ("Mum's Pixel") and removed.
- While the box connects, the entry shows it; a failure is shown at the entry and the old choice comes back.
- **Pair a phone** opens the box for two minutes, with a countdown and a button to close it early.
- While a phone plays, the player shows title, artist and position of the phone and "from Mum's Pixel". Seeking,
  shuffle and the queue are hidden, because the phone does not offer them reliably.

### Actions and state

| Action or query | Meaning |
| --- | --- |
| `phone_audio.status` | choice, active phone, phones (id, name, connected, playing, last seen), end of the pairing window |
| `phone_audio.select(phone)` | id of a phone, `auto` or `off`; also usable on a card ("Dad's phone") |
| `phone_audio.pair(minutes=2)`, `phone_audio.stop_pairing` | open and close the pairing window |
| `phone_audio.rename(phone, name)`, `phone_audio.forget(phone)` | manage the phones |

Every change is published, so all open web apps show the same choice.

## Design

### 1. System: `lauschctl setup bluetooth`

- Enable `bluetooth.service` and lift the rfkill block. The option "Also switch Bluetooth off" of the boot step
  does the opposite: choosing one resets the other.
- WirePlumber (user configuration): `monitor.bluez.seat-monitoring = disabled` (a box has no login on a screen),
  `bluez5.roles = [ a2dp_sink ]` (no calls), `bluez5.codecs = [ sbc ]`.
- Realtime priority for the user's services: a drop-in for `user@.service` with `LimitRTPRIO`, as the limit is 0 on
  Raspberry Pi OS without rtkit. Takes effect after a restart.
- Open: `a2dp_sink` alone also removes Bluetooth headphones as an output. Boxes that use them need `a2dp_source` too.

### 2. Plugin `phone_audio`

Talks to BlueZ over D-Bus with the pure-Python `dbus-fast`. It holds the agent, the pairing window, the names, the
choice and the connection; it watches `MediaTransport1` (a phone sends sound or not) and `MediaPlayer1` (what plays).
Pairing has no PIN, so the window is the only moment a stranger in range could pair: it closes after the time or
the first new phone, and a new phone appears in the web app at once.

### 3. Player backend `phone`

Registered at `player.backends`, active while a phone sends sound. Play, pause, next and previous go to the phone
over AVRCP. It has no content of its own, so cards never select it as the backend for music.

| Event | What happens |
| --- | --- |
| The phone starts while the box plays | the box stops its own playback (audiobooks and podcasts keep their position); the phone plays |
| The phone stops or goes out of range | the box stays silent; it does **not** go on by itself |
| A card is placed while the phone plays | the phone is paused, the card plays |
| [Time limits](../en/using/time-limits.md) or the sleep timer end playback | the phone is paused and stays muted if it starts again |
| The choice changes while the phone plays | see above; the box's own playback is not touched |

**Volume:** the phone turns its own stream up and down, the volume and maximum of the box apply after that. So the
phone can be quieter than the box allows, but not louder.

BlueZ also creates an input device for the media keys of the phone. The input module must ignore it, otherwise
the phone would control the box twice.

## Steps

1. Setup step, and on the Zero after a restart: SBC, no dropouts, phone reconnects.
2. Plugin with pairing, phones and **choice**, its web app block, tests with a fake BlueZ.
3. Player backend, hand-over, time limits, display in the player.
4. Pairing and phone cards, translations, user documentation, one hour of continuous playing.

After step 2 the box is usable as a speaker with a choice of phone; step 3 makes it part of the player.

## Decisions

1. **Automatic** is the default, so a box with one phone needs no choice.
2. A chosen phone stays chosen until someone changes it, also when it is away for days.
3. Everyone who can open the web app can change the choice, like all other functions of the player.
4. The box stops its own playback when an allowed phone starts.
