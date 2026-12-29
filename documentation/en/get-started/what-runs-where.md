# What runs where

Most of Lauschkiste runs on every supported computer. Some functions need certain hardware or a certain system; this page
lists them.

## Supported systems

| Computer | System |
| --- | --- |
| Raspberry Pi | Raspberry Pi OS Lite 12 (Bookworm) or 13 (Trixie) |
| PC, laptop or mini PC (x86, 64 bit) | Debian 12 or newer, Ubuntu 24.04 or newer, Linux Mint 22 or newer |
| another Linux | possible with Python 3.11 or newer, but you install the system packages yourself and `lauschctl setup` leaves out steps that need Debian |

Windows and macOS are not supported.

On a PC, `lauschctl setup` asks whether you are *just trying it out* or whether the computer is *a box of its own*. When
trying it out, it changes nothing on the system, so the functions marked **box** below are only offered for a box of its
own. A Raspberry Pi always counts as a box.

## Runs everywhere

Web app, library, playlists, audiobooks, podcasts, radio, servers at home (Audiobookshelf, OpenSubsonic, Jellyfin), time
limits, sleep timer, USB readers, USB buttons and media keys. Podcasts, radio and servers need the network; downloaded
episodes and audiobooks play without it.

## Needs something

| Function | Raspberry Pi | PC | What it needs |
| --- | --- | --- | --- |
| [Bluetooth headphones or speaker](../using/sound.md#bluetooth-headphones-or-speaker) | yes | yes | a Bluetooth adapter and PipeWire |
| [A phone plays through the box](../using/sound.md#a-phone-plays-through-the-box) | yes | box | a Bluetooth adapter, PipeWire with WirePlumber, a restart after the setup |
| [Screen on the box](../hardware/screen.md) | from the Pi 2 on, Pi 3 or better advised | box | an attached screen; not on a Pi Zero W or Pi 1 |
| [Switching the screen off](../hardware/screen.md) | yes | yes | a screen whose backlight can be controlled, which most HDMI screens lack |
| [The box's own WiFi](../using/wifi-hotspot.md) | yes | box | WiFi and NetworkManager |
| [Network folder (Samba)](../using/music.md#getting-files-onto-the-box) | yes | box | nothing more, the setup installs it |
| Web page without `:5556` (port 80) | yes | box | port 80 must be free |
| [RFID readers on the pins](../hardware/readers.md) (RC522, PN532, RDM6300) | yes | no | the pins of the Pi |
| [Buttons, knobs and LEDs on the pins](../hardware/buttons.md), pHAT BEAT | yes | no | the pins of the Pi |
| [Sound cards on the header](../hardware/sound-cards.md) | yes | no | the pins of the Pi |
| [Power button and battery monitor](../hardware/power.md) | yes | no | the pins of the Pi |

The Pi Zero W, Zero 2 W, 3, 4 and 5 have Bluetooth and WiFi built in. A Pi 1 or 2 needs USB adapters for them. `lauschctl
setup` only asks about phones when it finds a Bluetooth adapter. It installs PipeWire on a box; when just trying it
out, the computer has to bring it, as current desktops do.

## What we have tried

"Runs" in the tables means that it is built for it. On real devices the project has used:

- **Raspberry Pi Zero W** with Raspberry Pi OS 12 and 13, including a phone (Android) over Bluetooth,
- **Raspberry Pi 3 B** with Raspberry Pi OS 13.

On a PC every change is installed and started automatically, but phones over Bluetooth, the screen and the box's own WiFi
have not been tried there. For a PC with a screen take Debian: on Ubuntu the browser comes as a snap package, which is
untried. [Tell us](https://github.com/ladidadida/lauschkiste/issues) what works for you.
