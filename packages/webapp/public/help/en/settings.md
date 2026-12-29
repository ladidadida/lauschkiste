# Settings

Everything that only concerns Lauschkiste itself is set in the web app. Changes are saved right away; some take effect only after Lauschkiste restarts, then "Restart now" appears at the top. That restarts only the Lauschkiste service, not the whole box.

| Page | Content |
| --- | --- |
| Status | version, IP address, storage, temperature, battery |
| Playback & audio | outputs (name, device, volume limit), volume, player, audiobooks, podcasts, startup and shutdown sound, phones over Bluetooth, time limits, keys of USB devices and media keys |
| Cards | card list, placing the same card again, readers (delay, place instead of swipe, action when the card is taken off) |
| Library | covers, scanning, network drive (Samba) |
| Plugins | switch extensions on and off and set them up, e.g. music and audiobook servers, Raspberry Pi, GPIO buttons and rotary encoders, battery, power button |
| Hardware | device, pins and interfaces in use, pin conflicts |
| Screen | on-screen keyboard, switching the screen off, the kiosk (a reduced view for the screen on the box) and its look |
| System | restart, shut down, language, announcements |

## Plugins

Plugins add hardware and sources to Lauschkiste. Switching them on or off takes effect after a restart. If a plugin misses packages, "Install" on the plugins page installs them; that can take a few minutes.

## What only works on the box

Settings of the operating system need administrator rights and are made with `lauschctl setup` on the box: writing sound card, I²C/SPI and power-off pin to the boot configuration (`lauschctl setup raspi`), installing Samba, phones over Bluetooth, WiFi hotspot, boot optimisation, kiosk mode, setting up the reader. See [Commands on the box](/help/lauschctl).
