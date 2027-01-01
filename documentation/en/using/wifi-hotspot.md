# Away from home: the box opens its own WiFi

On a trip, at grandma's or in the car, there is no WiFi the box knows. With the *hotspot* the box then opens a WiFi of
its own. You connect your phone to it and open the web page as usual.

> [!IMPORTANT]
> While its hotspot is open, you reach the box only there. First make sure the box connects to your home WiFi, and have a
> second way in for the first try (screen and keyboard, or a cable).

## Switch it on

```bash
lauschctl setup autohotspot
```

The step needs NetworkManager (Raspberry Pi OS Bookworm and Trixie have it) and a WiFi adapter that can open a network
of its own. On an ordinary computer it is offered if NetworkManager looks after the WiFi there; setup says so if the
adapter cannot do it. It asks for a name, a password
and an address for the hotspot. Defaults:

| | Default |
| --- | --- |
| Name (SSID) | `<name of the box>` |
| Password | a random one, for example `kr7m-w4tz-9hcp` |
| Address of the box | `10.0.0.1` |

On a Raspberry Pi 3B or Zero W, the hotspot needs a WiFi firmware from the end of November 2026 or later; with an older one,
no device can log in (phones report a wrong password). Setup checks that and does not set up the hotspot then. To update
the firmware:

```bash
sudo apt update && sudo apt install --only-upgrade firmware-brcm80211
```

Then restart the box and set up the hotspot again. Raspberry Pi OS Bookworm does not have this firmware: on these two
models you need Trixie.

Write the password down. If you forget it, run the command again: it suggests the current one.

Try the hotspot once at home before you rely on it elsewhere (see below, `lauschkiste-hotspot open`).

## Use it

When the box finds no known WiFi (also after a restart), it opens the hotspot after about a minute, unless a network
cable is connected. Connect your phone to it with the password and open `http://10.0.0.1`.

Back home it connects to your WiFi again by itself: it looks for known networks every three minutes, but not while a
phone or another device is on the hotspot. Disconnect it if the box is to go back.

To open the hotspot although a known WiFi is there, for example to try it out:

```bash
sudo lauschkiste-hotspot open
```

It then stays open until the box joins a network from the WiFi page, restarts, or you close it with
`sudo lauschkiste-hotspot close`.

## Add a new WiFi

In the web app, open *Settings → System → WiFi* (switch the *WiFi* plugin on under *Plugins* first). The page shows the
connection and the hotspot, lists the saved networks and lets you search for a network, enter its password and join it.
You can also type the name and password of a network that is out of range and save it for later; the box connects
automatically when it becomes available.

If you forget the network the box is connected through, it only disconnects at first. The network is deleted as soon as you
reach the box over its hotspot, a cable or another network. Otherwise the box goes back to it after a few minutes.

You can also join a new network while you are on the hotspot:

1. The hotspot restarts briefly, because it moves to the radio channel of the new network. If your phone does not
   connect again by itself, connect it to the hotspot once more.
2. If the password is wrong, the page says so after a few seconds, and the hotspot stays open.
3. If it works, the page shows the new address of the box and whether your phone also finds it at
   `http://<name of the box>.local`. The hotspot is still open.
4. Now connect your phone to the same network as the box and go back to the page. Or tap *Close hotspot now*: many phones
   then change by themselves.
5. When the page reaches the box in the new network, it loads again from there and closes the hotspot. Keep it open until
   then.

If you close the page before that, the hotspot stays open, and the box can be reached in both networks. Open the WiFi page
again to close it. After a restart, the box is only in the new network.

Not every WiFi adapter can do hotspot and network at once, and the hotspot can only move to a 2.4 GHz network. Otherwise
the page asks whether the box may close the hotspot first, and tells you how to reach it afterwards: if it works, connect
your phone to the same network and open `http://<name of the box>.local`. If it does not, the box opens the hotspot again
after about a minute; connect to it, and the WiFi page names the reason. The question also comes when you enter a refused
password again.

Searching works while the hotspot is open, too; if your WiFi adapter finds nothing then, type the network name.

Without the web app, log in to the box with SSH (`ssh <user>@10.0.0.1`) and use `sudo raspi-config`
(*System options → Wireless LAN*) or `nmtui`.

## Switch it off

```bash
lauschctl setup autohotspot
```

Answer the first question with no and the hotspot is removed. If you are connected over it, the connection ends.

Without it, the box is no longer reachable when no known WiFi is around.

## If it does not work

```bash
sudo lauschkiste-hotspot status
sudo journalctl -u lauschkiste-hotspot.service -n 50
```

If the box does not connect to your home WiFi, it falls back to the hotspot so you still have a way in. Check the
WiFi settings then.
