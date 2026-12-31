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
| Name (SSID) | `Lauschkiste_<name of the box>` |
| Password | a random one, for example `kr7m-w4tz-9hcp` |
| Address of the box | `10.0.0.1` |

Write the password down. If you forget it, run the command again: it suggests the current one.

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

You can do this while you are on the hotspot. The box has one WiFi radio, so it closes the hotspot to join the new
network, and your phone loses the connection for a moment. If joining works, connect your phone to your own WiFi and
open `http://<name of the box>.local`. If it fails (wrong password, out of range), the box opens the hotspot again after
a minute; connect to it and the WiFi page tells you why. Searching works while the hotspot is open, too;
if your WiFi adapter finds nothing then, type the name of the network.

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
