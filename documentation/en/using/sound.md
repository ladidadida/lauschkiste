# Sound and Bluetooth

The box plays through the sound output of the Raspberry Pi: the headphone jack, a USB speaker, HDMI, a sound card that
sits on the header ([sound cards](../hardware/sound-cards.md)), or Bluetooth. Sound goes through PipeWire, which
current Raspberry Pi OS brings along.

Lauschkiste knows **two outputs**: the *primary* one, which must be there after every start (your speaker or sound card),
and an optional *secondary* one for Bluetooth headphones or a Bluetooth speaker. In the web page you switch between them.

## No sound?

Check on the box (log in with SSH, see [Install](../get-started/install.md#2-log-in-to-the-box)):

```bash
wpctl status                                       # lists the outputs ("Sinks"), the starred one is the default
wpctl set-default <id>                             # make another one the default
alsamixer                                          # volume of the sound card (leave with Esc)
pw-play /usr/share/sounds/alsa/Front_Center.wav    # play a test sound
```

If the test sound works but Lauschkiste is silent, look at Settings → Playback and audio and at the volume limit. If
even the test sound is silent, the problem is the sound card, not Lauschkiste.

## Choosing the outputs

```bash
lauschctl setup audio
```

lists the outputs of the box and asks which one is primary and which one secondary. Outputs of sound cards are named
after the card (for example "HiFiBerry DAC+"). Without this step the box uses the system's default output.

## Bluetooth headphones or speaker

Pair once, then register the device as the secondary output.

```bash
bluetoothctl
```

Put the headphones into pairing mode, then in `bluetoothctl`:

```text
scan on          wait until your device shows up, note its address (C4:FB:20:63:C0:FE)
scan off
pair C4:FB:20:63:C0:FE
trust C4:FB:20:63:C0:FE
connect C4:FB:20:63:C0:FE
exit
```

If `bluetoothctl` complains about permissions, start it with `sudo`. After a few seconds `wpctl status` should list the
device as an output (`bluez_output...`); test it with `pw-play`. If not, switch the headphones off and on. Then run
`lauschctl setup audio` again and choose the headphones as the secondary output.

Bluetooth is on by default; do not answer *yes* to "also switch Bluetooth off" in `lauschctl setup`.

## A phone plays through the box

Some things only play in the app of their provider, such as audiobooks of a lending library or of Audible. For these the
box can be the Bluetooth loudspeaker of a phone. It needs a Bluetooth adapter
(built into the Pi Zero W, Zero 2 W, 3, 4 and 5) and Raspberry Pi OS 12 or 13, or a PC set up as a box of its own; see
[What runs where](../get-started/what-runs-where.md). Set it up once on the box, then restart it:

```bash
lauschctl setup bluetooth
```

Then choose **Pair a phone** in the web app under Settings → Playback and audio (or in the player, behind the phone symbol)
and select the box in the Bluetooth settings of the phone. There is no PIN, so the box can only be paired for two
minutes, and the first new phone ends the pairing. The box has the same name there as in the network; set another one in
the settings of the plugin (`device_name`).

**Which phone may play** is set in the same place. Only one is connected at a time:

- **A certain phone**: only this one gets on the box until you choose something else. If it can't be reached, the
  previous choice stays.
- **Automatic**: the first phone that connects has the box until it disconnects.
- **Off**: no phone.

<img src="../../assets/screenshots/en/phone.png" alt="Phone as source: the choice of the phone" width="260">

When nothing plays on the box, the phone can play at once. Something that plays is not interrupted: a sound tells that a
phone has connected, and the player offers **Switch to the phone**. Until then the box keeps the phone paused. Change the
sound in the settings of the plugin (`connect_sound`, empty for none).

The player then shows the title from the phone, and pause, next and previous control the phone. A card stops the phone and plays. When the phone has been silent for five minutes or is gone, the player shows
again what the box played before. Time limits, the sleep timer and the maximum volume apply to the phone too.

On cards there are the actions `phone_audio.select` (a phone, `auto` or `off`) and `phone_audio.pair`.

With this setup Bluetooth uses only the codec SBC, also for headphones: with several, some phones keep switching between
them and the sound breaks off.

## Buttons on Bluetooth headphones

The play, next, previous and volume buttons of headphones appear as input devices. To let the box react to them, set
`input.media_keys: true` in the settings (off by default so a keyboard on a desktop computer does not take over). The
buttons run the matching actions (pause, next, volume). Other keys and USB buttons are described in
[Buttons and knobs](../hardware/buttons.md).

To change between the speaker and the headphones from a card or a button, use the action `volume.toggle_output`.

## Volume

- The slider in the player sets the volume.
- `volume.soft_max_volume` (default 70) is the highest volume that can be set, a protection for ears. Change it in the
  web page under Settings → Playback and audio.
- `volume.startup_volume` (default 40) is the volume after a start.

## Startup and shutdown sound

The box plays a sound when it is switched on and when it is switched off. When it only restarts, after an update, with
*Restart now* or with a reboot, it stays silent, so an update at night wakes nobody. Choose other sounds or none under
Settings → Playback and audio (empty for none).
