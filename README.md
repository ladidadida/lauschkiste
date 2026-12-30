# Lauschkiste

<p align="center">
  <img src="documentation/assets/logo/white/lauschkiste-logo-text-berry-white.svg" alt="Lauschkiste" width="380">
</p>

**An open-source RFID audio player for kids.** Put a card on the box and music or an audiobook
starts. Made for the Raspberry Pi, runs on any Linux computer, managed from any browser.

[![Python checks and tests](https://github.com/ladidadida/lauschkiste/actions/workflows/pythonpackage_future3.yml/badge.svg?branch=main)](https://github.com/ladidadida/lauschkiste/actions/workflows/pythonpackage_future3.yml)
[![Wheels and install](https://github.com/ladidadida/lauschkiste/actions/workflows/wheels.yml/badge.svg?branch=main)](https://github.com/ladidadida/lauschkiste/actions/workflows/wheels.yml)

*Lauschkiste* is German: *lauschen* means to listen closely, *die Kiste* is the box.
Say it like "LOWSH-kiss-tuh".

> [!NOTE]
> Lauschkiste is young: it runs on real boxes every day, but until version 1.0 settings, card formats and
> interfaces may still change between versions.

<p align="center">
  <img src="documentation/assets/screenshots/en/player.png" alt="The player in the web app" height="330">
  <img src="documentation/assets/screenshots/en/phone.png" alt="Choosing which phone plays through the box" height="330">
  <img src="documentation/assets/screenshots/en/kiosk.png" alt="The view for children on a screen on the box" height="330">
</p>

## Features

- RFID/NFC cards start albums, audiobooks, podcasts, radio stations or actions (volume, timers, shutdown, ...)
- Music with playlists, audiobooks that continue where they stopped, podcasts (search, subscribe, import from other
  apps, ARD Sounds) and internet radio (search, M3U/PLS)
- Your own servers: audiobooks from [Audiobookshelf](https://www.audiobookshelf.org) (with downloads for offline use),
  music from [Navidrome](https://www.navidrome.org) and other OpenSubsonic servers or [Jellyfin](https://jellyfin.org)
- A Bluetooth loudspeaker for phones, for what only plays in an app; the web app or a card chooses which phone
  (needs a Bluetooth adapter)
- Quiet hours, a daily listening time and a sleep timer
- Web app for the library, cards, settings and playback, in German and English; a reduced view for children on a
  screen on the box (Raspberry Pi 3 or better, or a PC)
- Built-in player, no extra audio daemon needed
- Plugins for RFID readers, hardware on the pins of a Raspberry Pi (buttons, encoders, LED, battery), podcast and radio directories
  and more; plugins bring their own translations
- Runs on a Raspberry Pi (from the Zero up) and on any Linux computer; Raspberry Pi hardware support is a plugin
- One-line installation, setup steps you can re-run safely, updates from the command line

> **Power button and battery are experimental** and hardly tested on real hardware. Wrong charger settings can overcharge
> a battery and set it on fire. Read [Power button and battery](documentation/en/hardware/power.md) before you use them.

Which function needs which hardware and system: [What runs where](documentation/en/get-started/what-runs-where.md)
([Deutsch](documentation/de/get-started/what-runs-where.md)).

## Installation

The same line installs Lauschkiste on

- a **Raspberry Pi** with Raspberry Pi OS Lite (version 12 or 13),
- a **PC, laptop or mini PC** (x86, 64 bit) with Debian 12, Ubuntu 24.04, Linux Mint 22 or newer, as a box of its own or just to try it out.

```bash
curl -fsSL https://raw.githubusercontent.com/ladidadida/lauschkiste/main/install.sh | bash
```

Then set up the machine with `lauschctl setup` and open `http://<your-pi>` (on other machines `http://<host>:5556`).
Details: [Install](documentation/en/get-started/install.md) ([Deutsch](documentation/de/get-started/install.md)),
[On a PC, laptop or mini PC](documentation/en/get-started/other-computers.md) ([Deutsch](documentation/de/get-started/other-computers.md)).

```bash
lauschctl setup --check    # what is set up on this machine
lauschctl plugin list      # installed plugins
lauschctl update           # newer version
```

## Documentation

- [Guide](https://ladidadida.github.io/lauschkiste/en/) ([Deutsch](https://ladidadida.github.io/lauschkiste/de/)): installation, use, hardware, maintenance (the same pages are in [documentation/](documentation/README.md))
- [For developers](documentation/developers/README.md): architecture, plugins, development setup

## Origin

Lauschkiste grew out of [Phoniebox](https://github.com/MiczFlor/RPi-Jukebox-RFID)
([phoniebox.de](https://phoniebox.de/)), the RFID jukebox started by Micz Flor, and keeps its
history. Thanks to the Phoniebox community for many years of work and ideas. Lauschkiste
reworked the core (REST API, plugin system, packaging) and goes its own way since; see
[the design record](documentation/developers/roadmap-core-architecture.md). It is not a drop-in replacement:
settings and card files of Phoniebox are not compatible.

The RC522 driver in the RFID reader plugin is [pi-rc522-gpiozero](https://github.com/hoffie/pi-rc522-gpiozero), a
port of [pi-rc522](https://github.com/ondryaso/pi-rc522) by Ondřej Ondryáš (MIT, its license is included). The
start and shutdown sounds are generated by [`ci/make_sounds.py`](ci/make_sounds.py) and belong to the project.

## License

MIT, see [LICENSE](LICENSE). The logo has its own [usage note](documentation/assets/logo/README.md#use).
