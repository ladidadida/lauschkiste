const commands = {
  getSingleCoverArt: {
    rest: { method: 'GET', path: '/api/v1/library/cover/song' },
  },
  getAlbumCoverArt: {
    rest: { method: 'GET', path: '/api/v1/library/cover/album' },
  },
  librarySources: {
    rest: { method: 'GET', path: '/api/v1/library/sources' },
  },
  libraryItems: {
    rest: { method: 'GET', path: '/api/v1/library/items' },
  },
  songList: {
    rest: { method: 'GET', path: '/api/v1/library/songs' },
  },
  getSongByUrl: {
    rest: { method: 'GET', path: '/api/v1/library/song' },
    argKeys: ['song_url', 'provider']
  },
  librarySearch: {
    rest: { method: 'GET', path: '/api/v1/library/search' },
    argKeys: ['query', 'provider'],
  },
  rfidLearn: {
    rest: { method: 'POST', path: '/api/v1/rfid/learn' },
    argKeys: ['seconds'],
  },
  rfidStopLearning: {
    rest: { method: 'POST', path: '/api/v1/rfid/learn/stop' },
  },
  cardsList: {
    rest: { method: 'GET', path: '/api/v1/cards' },
  },
  registerCard: {
    rest: { method: 'POST', path: '/api/v1/cards' },
  },
  deleteCard: {
    rest: { method: 'DELETE', path: '/api/v1/cards/{card_id}' },
  },
  playerstatus: {
    rest: { method: 'GET', path: '/api/v1/player/status' },
  },

  // Player Actions
  play: {
    rest: { method: 'POST', path: '/api/v1/player/play' },
    cardAction: 'player.play',
  },
  play_single: {
    rest: { method: 'POST', path: '/api/v1/player/song' },
    cardAction: 'player.play_single',
    argKeys: ['song_url', 'provider']
  },
  play_folder: {
    rest: { method: 'POST', path: '/api/v1/player/folder' },
    cardAction: 'player.play_folder',
    argKeys: ['folder']
  },
  play_album: {
    rest: { method: 'POST', path: '/api/v1/player/album' },
    cardAction: 'player.play_album',
    argKeys: ['albumartist', 'album', 'content_uri', 'provider']
  },
  pause: {
    rest: { method: 'POST', path: '/api/v1/player/pause' },
    cardAction: 'player.pause',
  },
  prev_song: {
    rest: { method: 'POST', path: '/api/v1/player/prev' },
    cardAction: 'player.prev',
  },
  next_song: {
    rest: { method: 'POST', path: '/api/v1/player/next' },
    cardAction: 'player.next',
  },
  toggle: {
    rest: { method: 'POST', path: '/api/v1/player/toggle' },
    cardAction: 'player.toggle',
  },
  shuffle: {
    rest: { method: 'POST', path: '/api/v1/player/shuffle' },
    cardAction: 'player.shuffle',
    argKeys: ['option'],
  },
  repeat: {
    rest: { method: 'POST', path: '/api/v1/player/repeat' },
    cardAction: 'player.repeat',
    argKeys: ['option'],
  },
  playerQueue: {
    rest: { method: 'GET', path: '/api/v1/player/queue' },
  },
  jump: {
    rest: { method: 'POST', path: '/api/v1/player/jump' },
    argKeys: ['position'],
  },
  setSpeed: {
    rest: { method: 'POST', path: '/api/v1/player/speed' },
    argKeys: ['speed'],
  },
  stop_after_current: {
    rest: { method: 'POST', path: '/api/v1/player/stop-after-current' },
    argKeys: ['enabled'],
  },
    seek: {
    // Renamed kwarg new_time -> position to match the REST body; only caller is seekbar.jsx.
    rest: { method: 'POST', path: '/api/v1/player/seek' },
    argKeys: ['position'],
  },

  // Time limits
  timeLimitsStatus: {
    rest: { method: 'GET', path: '/api/v1/time_limits/status' },
  },

  // Audiobooks
  audiobooksList: {
    rest: { method: 'GET', path: '/api/v1/audiobooks' },
  },
  audiobook_play: {
    rest: { method: 'POST', path: '/api/v1/audiobooks/play' },
    cardAction: 'audiobooks.play',
    argKeys: ['book'],
  },
  audiobook_restart: {
    rest: { method: 'POST', path: '/api/v1/audiobooks/restart' },
    cardAction: 'audiobooks.restart',
    argKeys: ['book'],
  },
  audiobookHide: {
    rest: { method: 'POST', path: '/api/v1/audiobooks/hide_from_continue' },
    argKeys: ['book', 'source'],
  },
  audiobookSetFinished: {
    rest: { method: 'POST', path: '/api/v1/audiobooks/set_finished' },
    argKeys: ['book', 'finished'],
  },
  audiobookGet: {
    rest: { method: 'GET', path: '/api/v1/audiobooks/book' },
    argKeys: ['book'],
  },
  audiobookEdit: {
    rest: { method: 'POST', path: '/api/v1/audiobooks/edit_book' },
    argKeys: ['book', 'title', 'author', 'chapters'],
  },
  audiobookRemoveCover: {
    rest: { method: 'POST', path: '/api/v1/audiobooks/remove_cover' },
    argKeys: ['book'],
  },

  // Playlists
  playlistsList: {
    rest: { method: 'GET', path: '/api/v1/playlists' },
  },
  playlistGet: {
    rest: { method: 'GET', path: '/api/v1/playlists/playlist' },
    argKeys: ['playlist'],
  },
  playlistCreate: {
    rest: { method: 'POST', path: '/api/v1/playlists' },
    argKeys: ['title', 'files'],
  },
  playlistSave: {
    rest: { method: 'PUT', path: '/api/v1/playlists/{playlist}' },
    argKeys: ['playlist', 'title', 'files'],
  },
  playlistAdd: {
    rest: { method: 'POST', path: '/api/v1/playlists/add' },
    argKeys: ['playlist', 'files'],
  },
  playlistDelete: {
    rest: { method: 'DELETE', path: '/api/v1/playlists/{playlist}' },
    argKeys: ['playlist'],
  },
  playlist_play: {
    rest: { method: 'POST', path: '/api/v1/playlists/play' },
    cardAction: 'playlists.play',
    argKeys: ['playlist'],
  },

  // Downloads to the box (core cache) and the state of the Audiobookshelf server
  audiobookshelfStatus: {
    rest: { method: 'GET', path: '/api/v1/audiobookshelf/status' },
  },
  cacheDownloads: {
    rest: { method: 'GET', path: '/api/v1/cache/downloads' },
  },
  cacheDownload: {
    rest: { method: 'POST', path: '/api/v1/cache/download' },
    argKeys: ['source', 'item'],
  },
  cacheCancel: {
    rest: { method: 'POST', path: '/api/v1/cache/cancel' },
    argKeys: ['source', 'item'],
  },
  cacheRemove: {
    rest: { method: 'POST', path: '/api/v1/cache/remove' },
    argKeys: ['source', 'item'],
  },

  // Radio
  radioStations: {
    rest: { method: 'GET', path: '/api/v1/radio/stations' },
  },
  addRadioStation: {
    rest: { method: 'POST', path: '/api/v1/radio/stations' },
    argKeys: ['name', 'url', 'logo'],
  },
  updateRadioStation: {
    rest: { method: 'PUT', path: '/api/v1/radio/stations/{station}' },
    argKeys: ['station', 'name', 'url', 'logo'],
  },
  deleteRadioStation: {
    rest: { method: 'DELETE', path: '/api/v1/radio/stations/{station}' },
    argKeys: ['station'],
  },
  forgetRadioRecent: {
    rest: { method: 'POST', path: '/api/v1/radio/forget_recent' },
    argKeys: ['station'],
  },
  radioDirectories: {
    rest: { method: 'GET', path: '/api/v1/radio/directories' },
  },
  radioSearch: {
    rest: { method: 'GET', path: '/api/v1/radio/search' },
    argKeys: ['term', 'directory'],
  },
  radioTop: {
    rest: { method: 'GET', path: '/api/v1/radio/top' },
    argKeys: ['directory'],
  },
  importRadioPlaylist: {
    rest: { method: 'POST', path: '/api/v1/radio/import_playlist' },
    argKeys: ['content'],
  },
  exportRadioPlaylist: {
    rest: { method: 'GET', path: '/api/v1/radio/export_playlist' },
  },
  radio_play: {
    rest: { method: 'POST', path: '/api/v1/radio/play' },
    cardAction: 'radio.play',
    argKeys: ['station'],
  },

  // Podcasts
  podcastsList: {
    rest: { method: 'GET', path: '/api/v1/podcasts' },
  },
  podcastEpisodes: {
    rest: { method: 'GET', path: '/api/v1/podcasts/{podcast}/episodes' },
    argKeys: ['podcast'],
  },
  podcastDirectories: {
    rest: { method: 'GET', path: '/api/v1/podcasts/directories' },
  },
  podcastSearch: {
    rest: { method: 'GET', path: '/api/v1/podcasts/search' },
    argKeys: ['term', 'directory'],
  },
  podcastTop: {
    rest: { method: 'GET', path: '/api/v1/podcasts/top' },
    argKeys: ['directory'],
  },
  importPodcastOpml: {
    rest: { method: 'POST', path: '/api/v1/podcasts/import_opml' },
    argKeys: ['content'],
  },
  exportPodcastOpml: {
    rest: { method: 'GET', path: '/api/v1/podcasts/export_opml' },
  },
  addPodcast: {
    rest: { method: 'POST', path: '/api/v1/podcasts' },
    argKeys: ['url', 'name'],
  },
  renamePodcast: {
    rest: { method: 'PUT', path: '/api/v1/podcasts/{podcast}' },
    argKeys: ['podcast', 'name'],
  },
  podcastSetAfterEpisode: {
    rest: { method: 'POST', path: '/api/v1/podcasts/set_after_episode' },
    argKeys: ['podcast', 'after_episode'],
  },
  deletePodcast: {
    rest: { method: 'DELETE', path: '/api/v1/podcasts/{podcast}' },
    argKeys: ['podcast'],
  },
  refreshPodcasts: {
    rest: { method: 'POST', path: '/api/v1/podcasts/refresh' },
    argKeys: ['podcast'],
  },
  podcast_play: {
    rest: { method: 'POST', path: '/api/v1/podcasts/play' },
    cardAction: 'podcasts.play',
    argKeys: ['podcast', 'episode', 'after_episode'],
  },
  podcastHide: {
    rest: { method: 'POST', path: '/api/v1/podcasts/hide_from_continue' },
    argKeys: ['podcast'],
  },
  podcastSetHeard: {
    rest: { method: 'POST', path: '/api/v1/podcasts/set_heard' },
    argKeys: ['podcast', 'episode', 'heard'],
  },

  // Volume
  getVolume: {
    rest: { method: 'GET', path: '/api/v1/volume' },
  },
  setVolume: {
    rest: { method: 'PUT', path: '/api/v1/volume' },
    argKeys: ['volume'],
  },
  setMaxVolume: {
    rest: { method: 'PUT', path: '/api/v1/volume/soft-max' },
    argKeys: ['max_volume'],
  },
  toggleMuteVolume: {
    rest: { method: 'POST', path: '/api/v1/volume/mute' },
  },
  change_volume: {
    rest: { method: 'POST', path: '/api/v1/volume/change' },
    cardAction: 'volume.change_volume',
    argKeys: ['step'],
  },
  getAudioOutputs: {
    rest: { method: 'GET', path: '/api/v1/volume/outputs' },
  },
  setAudioOutput: {
    rest: { method: 'PUT', path: '/api/v1/volume/outputs/active' },
    argKeys: ['name'],
  },
  toggle_output: {
    rest: { method: 'POST', path: '/api/v1/volume/outputs/toggle' },
    cardAction: 'volume.toggle_output',
  },

  // Timers
  listTimers: {
    rest: { method: 'GET', path: '/api/v1/timers' },
  },
  startTimer: {
    rest: { method: 'POST', path: '/api/v1/timers/start' },
    argKeys: ['timer', 'wait_seconds'],
  },
  cancelTimer: {
    rest: { method: 'POST', path: '/api/v1/timers/cancel' },
    argKeys: ['timer'],
  },
  timer_stop_player: {
    cardAction: 'timers.start',
    cardArgs: { timer: 'stop_player' },
    argKeys: ['wait_seconds'],
  },
  timer_fade_volume: {
    cardAction: 'timers.start',
    cardArgs: { timer: 'fade_volume' },
    argKeys: ['wait_seconds'],
  },
  timer_shutdown: {
    cardAction: 'timers.start',
    cardArgs: { timer: 'shutdown' },
    argKeys: ['wait_seconds'],
  },

  // System
  getIpAddresses: {
    rest: { method: 'GET', path: '/api/v1/system/ip-addresses' },
  },
  say_my_ip: {
    rest: { method: 'POST', path: '/api/v1/system/say_my_ip' },
    cardAction: 'system.say_my_ip',
  },

  listActions: {
    rest: { method: 'GET', path: '/api/v1/actions' },
  },
  shutdown: {
    rest: { method: 'POST', path: '/api/v1/hardware/shutdown' },
    cardAction: 'hardware.shutdown',
  },
  reboot: {
    rest: { method: 'POST', path: '/api/v1/hardware/reboot' },
    cardAction: 'hardware.reboot',
  },

  // Settings
  moduleSettings: {
    rest: { method: 'GET', path: '/api/v1/settings/modules/{name}' },
    argKeys: ['name'],
  },
  updateModuleSettings: {
    rest: { method: 'PUT', path: '/api/v1/settings/modules/{name}' },
    argKeys: ['name', 'values'],
  },
  moduleSettingsList: {
    rest: { method: 'GET', path: '/api/v1/settings/modules' },
  },
  restartState: {
    rest: { method: 'GET', path: '/api/v1/settings/restart' },
  },
  restartService: {
    rest: { method: 'POST', path: '/api/v1/system/restart_service' },
  },
  pluginsList: {
    rest: { method: 'GET', path: '/api/v1/plugins' },
  },
  setPluginEnabled: {
    rest: { method: 'PUT', path: '/api/v1/plugins/{name}' },
    argKeys: ['name', 'enabled'],
  },
  phoneAudioStatus: {
    rest: { method: 'GET', path: '/api/v1/phone_audio/status' },
  },
  phoneAudioSelect: {
    rest: { method: 'POST', path: '/api/v1/phone_audio/select' },
    cardAction: 'phone_audio.select',
    argKeys: ['phone'],
  },
  phoneAudioPlay: {
    rest: { method: 'POST', path: '/api/v1/phone_audio/play' },
  },
  phoneAudioPair: {
    rest: { method: 'POST', path: '/api/v1/phone_audio/pair' },
    cardAction: 'phone_audio.pair',
  },
  phoneAudioStopPairing: {
    rest: { method: 'POST', path: '/api/v1/phone_audio/stop_pairing' },
  },
  phoneAudioRename: {
    rest: { method: 'POST', path: '/api/v1/phone_audio/rename' },
    argKeys: ['phone', 'name'],
  },
  phoneAudioForget: {
    rest: { method: 'POST', path: '/api/v1/phone_audio/forget' },
    argKeys: ['phone'],
  },
  sambaStatus: {
    rest: { method: 'GET', path: '/api/v1/samba/status' },
  },
  sambaShare: {
    rest: { method: 'POST', path: '/api/v1/samba/share' },
    argKeys: ['enabled'],
  },
  sambaPassword: {
    rest: { method: 'PUT', path: '/api/v1/samba/password' },
    argKeys: ['password'],
  },
  wifiStatus: {
    rest: { method: 'GET', path: '/api/v1/wifi/status' },
  },
  wifiNetworks: {
    rest: { method: 'GET', path: '/api/v1/wifi/networks' },
  },
  wifiScan: {
    rest: { method: 'GET', path: '/api/v1/wifi/scan' },
    argKeys: ['rescan'],
  },
  wifiConnect: {
    rest: { method: 'POST', path: '/api/v1/wifi/connect' },
    argKeys: ['ssid', 'password', 'hidden'],
  },
  wifiSave: {
    rest: { method: 'POST', path: '/api/v1/wifi/save' },
    argKeys: ['ssid', 'password', 'hidden'],
  },
  wifiLeaveHotspot: {
    rest: { method: 'POST', path: '/api/v1/wifi/leave_hotspot' },
    argKeys: ['leave'],
  },
  wifiForget: {
    rest: { method: 'POST', path: '/api/v1/wifi/forget' },
    argKeys: ['name'],
  },
  installPluginExtras: {
    rest: { method: 'POST', path: '/api/v1/plugins/{name}/extras' },
    argKeys: ['name'],
  },
  hardwareState: {
    rest: { method: 'GET', path: '/api/v1/hardware' },
  },

  // Misc
  getAppSettings: {
    rest: { method: 'GET', path: '/api/v1/settings' },
  },

  setAppSettings: {
    rest: { method: 'PUT', path: '/api/v1/settings' },
    argKeys: ['settings'],
  },
};

export default commands;
