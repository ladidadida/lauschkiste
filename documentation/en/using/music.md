# Music and the library

The library is the folder where the box keeps its music and audiobooks. In the Lauschkiste home (`lauschctl home`
shows where; on a Raspberry Pi it is `~/lauschkiste`) it is `library`, with two folders in it:

```text
library/
├── music/        one folder per album
└── audiobooks/   one folder per audiobook
```

<img src="../../assets/screenshots/en/library.png" alt="The library: albums" width="260">

## Getting files onto the box

Whatever you use, each album goes into its own folder below `music` and each audiobook into its own folder below
`audiobooks`. The library notices new, changed and removed files by itself and scans a few seconds after the copying
has finished. The refresh button in the library starts a scan at once.

**In the web page.** Library → Folders → Upload: pick files or whole folders, up to 1 GiB per file. This needs nothing
else and works from a phone too.

**As a network folder (Samba).** If you prefer your file manager, switch on Samba with `lauschctl setup samba`. The box
then shows up as a network drive that holds only the library.

- Windows: `\\<name>\lauschkiste`
- macOS: `smb://<name>/lauschkiste` (Finder: Go, Connect to Server)
- Linux: `smb://<name>/lauschkiste`

The user name is the user you log in with over SSH. The password is a Samba password of its own (at least 8
characters); `lauschctl setup samba` asks for it, and you can change it in the web page under Settings → Library.
Without the `lauschctl` step you can also run `sudo smbpasswd -a <user>`.

## Music from a server at home

If your music already is on a server, the box can show its albums and playlists next to its own and stream them:

- The plugin *OpenSubsonic* works with [Navidrome](https://www.navidrome.org) and other servers with the Subsonic
  interface, such as Gonic or Ampache.
- The plugin *Jellyfin* works with the music of a [Jellyfin](https://jellyfin.org) server.

1. On the server, best create a user of its own for the box that sees only the music for children.
2. In the web page open Settings → Plugins, switch on the plugin and enter the server address, user name and password.
   A server with API keys (Navidrome from version 0.65) also takes a key: leave the user name empty then. Password and
   key are kept in a file only the box's user can read and are never shown again.
3. The albums and playlists appear under Library → Music, with a button per source to filter them. The search of the
   player finds their songs too. On a card they work like local albums.

This music needs the server to play; it cannot be downloaded to the box yet. The box's own playlists hold only songs of
its own library.

## Cover pictures

The web page shows the cover of an album if it finds one. It looks first for a picture inside the audio files, then for
a file `cover.jpg` or `cover.png` in the album folder:

```text
library/music/Simone Sommerland/
├── 01 Aramsamsam.mp3
├── 02 Das Rote Pferd.mp3
└── cover.jpg
```

A folder has one cover for all its files. If covers slow down a small box, switch them off under
Settings → General → *Show cover art*.

## Playlists

An album is played in the order of its files. For a list of your own, open Library → Music → **Playlists** and create
one. Add songs there with the search, or from an album: the button next to *Play* adds the whole album, the menu of a
song just that one. In the playlist the arrows change the order and the bin removes a song; *Save* keeps the changes.
Shuffle and repeat work as for albums. To put a playlist on a card choose *Play playlist* when registering the card. A
renamed playlist stays on its cards; a song deleted from the library is skipped.

These playlists are kept in `playlists` in the Lauschkiste home, as `.m3u` files.

### Playlist files in a folder

You can also write a plain text file with the extension `.m3u`: one file name per line, in the order you want. Put it
into a folder of its own:

```text
library/music/Wake-up songs/
└── playlist.m3u
```

```text
# lines starting with # are comments
Simone Sommerland/Die 30 besten Kindergartenlieder/08 - Pitsch, patsch, Pinguin.mp3
Bibi und Tina/Soundtrack/07 - Ordinary Girl.mp3
```

Paths are relative to `library/music`. The folder then shows the songs of the list instead of the file itself, and you
put it on a card like any folder. If a folder has more than one `.m3u`, only the first (by name) counts.

## Where the data lives

Music is in `library`. The index that makes browsing fast and the cover pictures are made again whenever needed, so
you may delete `settings/library.sqlite` and `cache/covers` without losing anything. Cards and settings are in
`settings`; see [Settings and files](../maintenance/configuration.md).
