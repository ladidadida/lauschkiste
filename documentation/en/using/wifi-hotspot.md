# Away from home: the box opens its own WiFi

On a trip, at grandma's or in the car, there is no WiFi the box knows. With the *hotspot* the box then opens a WiFi of
its own. You connect your phone to it and open the web page as usual.

> [!IMPORTANT]
> The hotspot changes how the box uses the network. If something goes wrong you lose the connection to the box and have
> to put the SD card into a computer to fix it. First make sure the box connects to your home WiFi, and do not switch the
> hotspot on while you can only reach the box by WiFi and have no second way in (screen and keyboard, or a cable).

## Switch it on

```bash
lauschctl setup autohotspot
```

The step needs a Raspberry Pi OS with NetworkManager (the Bookworm and Trixie versions). It asks for a name, a password
and an address for the hotspot. Defaults:

| | Default |
| --- | --- |
| Name (SSID) | `Lauschkiste_<name of the box>` |
| Password | `PlayItLoud!` (change it) |
| Address of the box | `10.0.0.1` |

## Use it

When the box finds no known WiFi (also after a restart), it opens the hotspot after a short time. Connect your phone to
it with the password and open `http://10.0.0.1`. Back home it connects to your WiFi again by itself.

## Add a new WiFi

In the web app, open *Settings → System → WiFi* (switch the *WiFi* plugin on under *Plugins* first). The page shows the
connection and the hotspot, lists the saved networks and lets you search for a network, enter its password and join it.
You can also type the name and password of a network that is out of range and save it for later; the box connects
automatically when it becomes available.

You can do this while you are on the hotspot. The box has one WiFi radio, so it closes the hotspot to join the new
network, and your phone loses the connection for a moment. If joining works, connect your phone to your own WiFi and
open `http://<name of the box>.local`. If it fails (wrong password, out of range), the box opens the hotspot again after
a minute; connect to it and the WiFi page tells you why. While the hotspot is open the box cannot search for networks:
type the name of the network.

Without the web app, log in to the box with SSH (`ssh <user>@10.0.0.1`) and use `sudo raspi-config`
(*System options → Wireless LAN*) or `nmtui`.

## Switch it off

```bash
sudo systemctl disable --now autohotspot.timer
```

Without it, the box is no longer reachable when no known WiFi is around.

## If it does not work

```bash
sudo systemctl status autohotspot.service
sudo journalctl -u autohotspot.service -n 50
```

If the box does not connect to your home WiFi, it falls back to the hotspot so you still have a way in. Check the
WiFi settings then.
