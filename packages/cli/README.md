# Lauschkiste

<img src="https://raw.githubusercontent.com/ladidadida/lauschkiste/main/documentation/assets/logo/white/lauschkiste-logo-text-berry-white.svg" alt="Lauschkiste" width="380">

**An open-source RFID audio player for kids.** Put a card on the box and music or an audiobook
starts. Made for the Raspberry Pi (from the Zero up), runs on any Linux computer, managed from any browser.

*Lauschkiste* is German: *lauschen* means to listen closely, *die Kiste* is the box.

## Features

- RFID/NFC cards start albums, audiobooks, podcasts, radio stations or actions (volume, timers, shutdown, ...)
- Audiobooks also from an Audiobookshelf server (with downloads for offline use), music also from OpenSubsonic
  (Navidrome, ...) and Jellyfin servers; podcast and radio search
- A Bluetooth loudspeaker for phones (needs a Bluetooth adapter)
- Quiet hours and a daily listening time
- Web app for the library, cards, settings and playback
- Built-in player, no extra audio daemon needed
- Plugins for RFID readers, Raspberry Pi hardware (buttons, encoders, LEDs, battery) and more
- Setup steps you can re-run safely, updates from the command line

Which function needs which hardware and system: [What runs where](https://ladidadida.github.io/lauschkiste/en/get-started/what-runs-where/).

## Installation

On a Raspberry Pi with Raspberry Pi OS (Lite), or a PC (x86, 64 bit) with Debian 12, Ubuntu 24.04 or newer, the installer sets up everything
(system packages, the service, the Samba share and more, asking before each step):

```bash
curl -fsSL https://raw.githubusercontent.com/ladidadida/lauschkiste/main/install.sh | bash
```

Only the Python package (Python 3.11 or newer, Linux, PortAudio for the sound output):

```bash
uv tool install lauschkiste                      # or: pipx install lauschkiste
lauschkiste                                      # start the server, the web app is on http://localhost:5556
```

This package installs the server (`lauschkiste`) and the management command `lauschctl`:

```bash
lauschctl setup --check    # what is set up on this machine
lauschctl plugin list      # installed plugins
lauschctl update           # newer version
```

## Packages

| Package | Contents |
| --- | --- |
| `lauschkiste` | this package: the commands |
| `lauschkiste-core` | the player, library, cards, volume, timers, web API and web app |
| `lauschkiste-plugins` | PC devices, RFID reader drivers, Samba share, Audiobookshelf, OpenSubsonic, Jellyfin, phones over Bluetooth, ARD Sounds, podcast and radio directories |
| `lauschkiste-plugins-raspberry-pi` | the Raspberry Pi as the device (pins, boot configuration, power) and its peripherals (GPIO buttons, LEDs, battery monitor, power button, pHAT BEAT) |

Plugins are installed next to this package and switched on in the web app or with
`lauschctl plugin enable <name>`.

## Documentation

- [Guide](https://ladidadida.github.io/lauschkiste/en/) (also in [German](https://ladidadida.github.io/lauschkiste/de/)): installation, use, hardware
- [For developers](https://ladidadida.github.io/lauschkiste/en/developers/): architecture, plugins, development setup

Until version 1.0 settings, card formats and interfaces may still change between versions.

## Origin and license

Lauschkiste grew out of [Phoniebox](https://github.com/MiczFlor/RPi-Jukebox-RFID), the RFID
jukebox started by Micz Flor, and keeps its history. It is not a drop-in replacement: settings and card files of
Phoniebox are not compatible. MIT license.
