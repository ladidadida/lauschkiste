# Table of Contents

* [lauschkiste](#lauschkiste)
* [lauschkiste.web\_server](#lauschkiste.web_server)
* [lauschkiste.web\_server.server](#lauschkiste.web_server.server)
  * [default\_webapp\_build\_dir](#lauschkiste.web_server.server.default_webapp_build_dir)
  * [BodySizeLimit](#lauschkiste.web_server.server.BodySizeLimit)
  * [KEEP\_ALIVE\_SEC](#lauschkiste.web_server.server.KEEP_ALIVE_SEC)
  * [FastApiServer](#lauschkiste.web_server.server.FastApiServer)
    * [start\_and\_wait](#lauschkiste.web_server.server.FastApiServer.start_and_wait)
* [lauschkiste.web\_server.webapp\_static](#lauschkiste.web_server.webapp_static)
  * [HASHED\_ASSETS\_DIR](#lauschkiste.web_server.webapp_static.HASHED_ASSETS_DIR)
  * [CACHE\_NEVER](#lauschkiste.web_server.webapp_static.CACHE_NEVER)
  * [register\_webapp\_routes](#lauschkiste.web_server.webapp_static.register_webapp_routes)
* [lauschkiste.web\_server.events](#lauschkiste.web_server.events)
  * [EventBroker](#lauschkiste.web_server.events.EventBroker)
    * [publish](#lauschkiste.web_server.events.EventBroker.publish)
  * [parse\_subscription\_command](#lauschkiste.web_server.events.parse_subscription_command)
* [lauschkiste.daemon](#lauschkiste.daemon)
  * [DEFAULT\_CONFIG\_TEMPLATE](#lauschkiste.daemon.DEFAULT_CONFIG_TEMPLATE)
  * [log\_active\_threads](#lauschkiste.daemon.log_active_threads)
  * [Daemon](#lauschkiste.daemon.Daemon)
    * [signal\_handler](#lauschkiste.daemon.Daemon.signal_handler)
* [lauschkiste.fastapi\_import](#lauschkiste.fastapi_import)
  * [import\_fastapi](#lauschkiste.fastapi_import.import_fastapi)
* [lauschkiste.common.statefile](#lauschkiste.common.statefile)
  * [write\_text](#lauschkiste.common.statefile.write_text)
  * [StateDict](#lauschkiste.common.statefile.StateDict)
* [lauschkiste.common.paths](#lauschkiste.common.paths)
  * [default\_home](#lauschkiste.common.paths.default_home)
  * [home](#lauschkiste.common.paths.home)
  * [set\_home](#lauschkiste.common.paths.set_home)
  * [resolve](#lauschkiste.common.paths.resolve)
  * [library\_dir](#lauschkiste.common.paths.library_dir)
  * [resource](#lauschkiste.common.paths.resource)
  * [library\_root](#lauschkiste.common.paths.library_root)
* [lauschkiste.common.config](#lauschkiste.common.config)
  * [ConfigHandler](#lauschkiste.common.config.ConfigHandler)
    * [loaded\_from](#lauschkiste.common.config.ConfigHandler.loaded_from)
    * [get](#lauschkiste.common.config.ConfigHandler.get)
    * [setdefault](#lauschkiste.common.config.ConfigHandler.setdefault)
    * [getn](#lauschkiste.common.config.ConfigHandler.getn)
    * [setn](#lauschkiste.common.config.ConfigHandler.setn)
    * [setndefault](#lauschkiste.common.config.ConfigHandler.setndefault)
    * [config\_dict](#lauschkiste.common.config.ConfigHandler.config_dict)
    * [is\_modified](#lauschkiste.common.config.ConfigHandler.is_modified)
    * [clear\_modified](#lauschkiste.common.config.ConfigHandler.clear_modified)
    * [save](#lauschkiste.common.config.ConfigHandler.save)
    * [load](#lauschkiste.common.config.ConfigHandler.load)
  * [get\_handler](#lauschkiste.common.config.get_handler)
  * [load\_yaml](#lauschkiste.common.config.load_yaml)
  * [ensure\_default\_config](#lauschkiste.common.config.ensure_default_config)
  * [write\_yaml](#lauschkiste.common.config.write_yaml)
* [lauschkiste.common.publishing](#lauschkiste.common.publishing)
  * [get\_bus](#lauschkiste.common.publishing.get_bus)
* [lauschkiste.common.publishing.bus](#lauschkiste.common.publishing.bus)
  * [EventBus](#lauschkiste.common.publishing.bus.EventBus)
    * [publish](#lauschkiste.common.publishing.bus.EventBus.publish)
    * [resend](#lauschkiste.common.publishing.bus.EventBus.resend)
    * [cache\_snapshot](#lauschkiste.common.publishing.bus.EventBus.cache_snapshot)
* [lauschkiste.common](#lauschkiste.common)
* [lauschkiste.common.simplecolors](#lauschkiste.common.simplecolors)
  * [Colors](#lauschkiste.common.simplecolors.Colors)
  * [resolve](#lauschkiste.common.simplecolors.resolve)
  * [print](#lauschkiste.common.simplecolors.print)
* [lauschkiste.common.search\_services](#lauschkiste.common.search_services)
  * [ask](#lauschkiste.common.search_services.ask)
  * [interleave](#lauschkiste.common.search_services.interleave)
* [lauschkiste.common.continue\_hidden](#lauschkiste.common.continue_hidden)
  * [Dismissed](#lauschkiste.common.continue_hidden.Dismissed)
* [lauschkiste.common.periodic](#lauschkiste.common.periodic)
* [lauschkiste.common.continue\_listening](#lauschkiste.common.continue_listening)
  * [relative](#lauschkiste.common.continue_listening.relative)
  * [PositionStore](#lauschkiste.common.continue_listening.PositionStore)
  * [ResumeTracker](#lauschkiste.common.continue_listening.ResumeTracker)
    * [\_\_init\_\_](#lauschkiste.common.continue_listening.ResumeTracker.__init__)
    * [set\_finished](#lauschkiste.common.continue_listening.ResumeTracker.set_finished)
    * [play](#lauschkiste.common.continue_listening.ResumeTracker.play)
* [lauschkiste.common.gitstate](#lauschkiste.common.gitstate)
  * [get\_git\_state](#lauschkiste.common.gitstate.get_git_state)
* [lauschkiste.common.logging\_setup](#lauschkiste.common.logging_setup)
  * [LogFiles](#lauschkiste.common.logging_setup.LogFiles)
  * [ColorFilter](#lauschkiste.common.logging_setup.ColorFilter)
    * [\_\_init\_\_](#lauschkiste.common.logging_setup.ColorFilter.__init__)
  * [PubStream](#lauschkiste.common.logging_setup.PubStream)
  * [PubStreamHandler](#lauschkiste.common.logging_setup.PubStreamHandler)
  * [FileSwitch](#lauschkiste.common.logging_setup.FileSwitch)
  * [set\_log\_files](#lauschkiste.common.logging_setup.set_log_files)
* [lauschkiste.runtime](#lauschkiste.runtime)
  * [Runtime](#lauschkiste.runtime.Runtime)
    * [started\_at](#lauschkiste.runtime.Runtime.started_at)
    * [shutdown\_signal](#lauschkiste.runtime.Runtime.shutdown_signal)
* [lauschkiste.version](#lauschkiste.version)
  * [version](#lauschkiste.version.version)
  * [version\_info](#lauschkiste.version.version_info)
* [lauschkiste.plugin\_api](#lauschkiste.plugin_api)
* [lauschkiste.framework](#lauschkiste.framework)
* [lauschkiste.framework.context](#lauschkiste.framework.context)
  * [ModuleConfig](#lauschkiste.framework.context.ModuleConfig)
  * [ModuleProxy](#lauschkiste.framework.context.ModuleProxy)
  * [Context](#lauschkiste.framework.context.Context)
    * [lock](#lauschkiste.framework.context.Context.lock)
    * [subscribe](#lauschkiste.framework.context.Context.subscribe)
* [lauschkiste.framework.module](#lauschkiste.framework.module)
  * [Module](#lauschkiste.framework.module.Module)
    * [concurrency](#lauschkiste.framework.module.Module.concurrency)
    * [settings](#lauschkiste.framework.module.Module.settings)
    * [needs](#lauschkiste.framework.module.Module.needs)
    * [compatible](#lauschkiste.framework.module.Module.compatible)
    * [ready](#lauschkiste.framework.module.Module.ready)
    * [settings\_changed](#lauschkiste.framework.module.Module.settings_changed)
    * [extra\_routes](#lauschkiste.framework.module.Module.extra_routes)
  * [CoreModule](#lauschkiste.framework.module.CoreModule)
  * [Plugin](#lauschkiste.framework.module.Plugin)
    * [extras](#lauschkiste.framework.module.Plugin.extras)
    * [title](#lauschkiste.framework.module.Plugin.title)
    * [provides](#lauschkiste.framework.module.Plugin.provides)
    * [setup\_kind](#lauschkiste.framework.module.Plugin.setup_kind)
    * [caution](#lauschkiste.framework.module.Plugin.caution)
    * [setup\_steps](#lauschkiste.framework.module.Plugin.setup_steps)
    * [detect](#lauschkiste.framework.module.Plugin.detect)
* [lauschkiste.framework.settings](#lauschkiste.framework.settings)
  * [ActionEntry](#lauschkiste.framework.settings.ActionEntry)
  * [storage](#lauschkiste.framework.settings.storage)
  * [secret\_fields](#lauschkiste.framework.settings.secret_fields)
  * [current\_values](#lauschkiste.framework.settings.current_values)
  * [SettingsStore](#lauschkiste.framework.settings.SettingsStore)
* [lauschkiste.framework.snapshots](#lauschkiste.framework.snapshots)
  * [check\_target](#lauschkiste.framework.snapshots.check_target)
* [lauschkiste.framework.version](#lauschkiste.framework.version)
  * [CONTRACT\_VERSION](#lauschkiste.framework.version.CONTRACT_VERSION)
* [lauschkiste.framework.errors](#lauschkiste.framework.errors)
  * [ContractError](#lauschkiste.framework.errors.ContractError)
  * [OperationError](#lauschkiste.framework.errors.OperationError)
  * [ActionError](#lauschkiste.framework.errors.ActionError)
* [lauschkiste.framework.plugins](#lauschkiste.framework.plugins)
  * [readable](#lauschkiste.framework.plugins.readable)
  * [package\_info](#lauschkiste.framework.plugins.package_info)
  * [installed](#lauschkiste.framework.plugins.installed)
  * [load](#lauschkiste.framework.plugins.load)
  * [taken\_by](#lauschkiste.framework.plugins.taken_by)
  * [missing\_needs](#lauschkiste.framework.plugins.missing_needs)
  * [incompatible](#lauschkiste.framework.plugins.incompatible)
  * [blocker](#lauschkiste.framework.plugins.blocker)
  * [why\_not\_enable](#lauschkiste.framework.plugins.why_not_enable)
  * [detected\_devices](#lauschkiste.framework.plugins.detected_devices)
  * [plugin\_extras](#lauschkiste.framework.plugins.plugin_extras)
  * [missing\_extras](#lauschkiste.framework.plugins.missing_extras)
  * [find\_uv](#lauschkiste.framework.plugins.find_uv)
  * [install\_command](#lauschkiste.framework.plugins.install_command)
  * [ExtrasInstaller](#lauschkiste.framework.plugins.ExtrasInstaller)
    * [start](#lauschkiste.framework.plugins.ExtrasInstaller.start)
  * [set\_enabled](#lauschkiste.framework.plugins.set_enabled)
  * [kind\_of](#lauschkiste.framework.plugins.kind_of)
  * [describe](#lauschkiste.framework.plugins.describe)
  * [translations](#lauschkiste.framework.plugins.translations)
* [lauschkiste.framework.interfaces](#lauschkiste.framework.interfaces)
  * [format\_signature](#lauschkiste.framework.interfaces.format_signature)
* [lauschkiste.framework.declarations](#lauschkiste.framework.declarations)
  * [OperationSpec](#lauschkiste.framework.declarations.OperationSpec)
    * [kind](#lauschkiste.framework.declarations.OperationSpec.kind)
  * [action](#lauschkiste.framework.declarations.action)
  * [query](#lauschkiste.framework.declarations.query)
  * [EventSpec](#lauschkiste.framework.declarations.EventSpec)
  * [ExtensionPoint](#lauschkiste.framework.declarations.ExtensionPoint)
    * [on\_register](#lauschkiste.framework.declarations.ExtensionPoint.on_register)
  * [ExtensionPointSpec](#lauschkiste.framework.declarations.ExtensionPointSpec)
  * [Operation](#lauschkiste.framework.declarations.Operation)
    * [validate\_args](#lauschkiste.framework.declarations.Operation.validate_args)
* [lauschkiste.framework.routes](#lauschkiste.framework.routes)
  * [response\_adapter](#lauschkiste.framework.routes.response_adapter)
  * [add\_response\_schemas](#lauschkiste.framework.routes.add_response_schemas)
  * [add\_settings\_routes](#lauschkiste.framework.routes.add_settings_routes)
  * [add\_plugin\_routes](#lauschkiste.framework.routes.add_plugin_routes)
* [lauschkiste.framework.catalog](#lauschkiste.framework.catalog)
  * [ActionCatalog](#lauschkiste.framework.catalog.ActionCatalog)
    * [on\_input](#lauschkiste.framework.catalog.ActionCatalog.on_input)
    * [validate](#lauschkiste.framework.catalog.ActionCatalog.validate)
    * [bind](#lauschkiste.framework.catalog.ActionCatalog.bind)
* [lauschkiste.framework.secrets](#lauschkiste.framework.secrets)
  * [SecretStore](#lauschkiste.framework.secrets.SecretStore)
    * [set](#lauschkiste.framework.secrets.SecretStore.set)
* [lauschkiste.framework.manager](#lauschkiste.framework.manager)
  * [discover\_plugins](#lauschkiste.framework.manager.discover_plugins)
  * [ModuleHandle](#lauschkiste.framework.manager.ModuleHandle)
  * [ModuleManager](#lauschkiste.framework.manager.ModuleManager)
    * [\_\_init\_\_](#lauschkiste.framework.manager.ModuleManager.__init__)
* [lauschkiste.core\_modules](#lauschkiste.core_modules)
* [lauschkiste.modules.playlists](#lauschkiste.modules.playlists)
* [lauschkiste.modules.playlists.module](#lauschkiste.modules.playlists.module)
  * [PlaylistSummary](#lauschkiste.modules.playlists.module.PlaylistSummary)
    * [duration](#lauschkiste.modules.playlists.module.PlaylistSummary.duration)
  * [PlaylistEntry](#lauschkiste.modules.playlists.module.PlaylistEntry)
    * [file](#lauschkiste.modules.playlists.module.PlaylistEntry.file)
    * [missing](#lauschkiste.modules.playlists.module.PlaylistEntry.missing)
  * [parse\_m3u](#lauschkiste.modules.playlists.module.parse_m3u)
  * [Playlists](#lauschkiste.modules.playlists.module.Playlists)
    * [list\_playlists](#lauschkiste.modules.playlists.module.Playlists.list_playlists)
    * [get\_playlist](#lauschkiste.modules.playlists.module.Playlists.get_playlist)
    * [create](#lauschkiste.modules.playlists.module.Playlists.create)
    * [save](#lauschkiste.modules.playlists.module.Playlists.save)
    * [add](#lauschkiste.modules.playlists.module.Playlists.add)
    * [delete](#lauschkiste.modules.playlists.module.Playlists.delete)
    * [play](#lauschkiste.modules.playlists.module.Playlists.play)
* [lauschkiste.modules.cache](#lauschkiste.modules.cache)
  * [CacheFile](#lauschkiste.modules.cache.CacheFile)
    * [size](#lauschkiste.modules.cache.CacheFile.size)
  * [CacheProvider](#lauschkiste.modules.cache.CacheProvider)
    * [plan](#lauschkiste.modules.cache.CacheProvider.plan)
    * [version](#lauschkiste.modules.cache.CacheProvider.version)
    * [removable](#lauschkiste.modules.cache.CacheProvider.removable)
* [lauschkiste.modules.cache.module](#lauschkiste.modules.cache.module)
  * [Cache](#lauschkiste.modules.cache.module.Cache)
    * [downloads](#lauschkiste.modules.cache.module.Cache.downloads)
    * [files](#lauschkiste.modules.cache.module.Cache.files)
    * [cached](#lauschkiste.modules.cache.module.Cache.cached)
    * [download](#lauschkiste.modules.cache.module.Cache.download)
    * [cancel](#lauschkiste.modules.cache.module.Cache.cancel)
    * [remove](#lauschkiste.modules.cache.module.Cache.remove)
* [lauschkiste.modules.cache.store](#lauschkiste.modules.cache.store)
  * [INTERNAL](#lauschkiste.modules.cache.store.INTERNAL)
  * [CacheStore](#lauschkiste.modules.cache.store.CacheStore)
    * [complete](#lauschkiste.modules.cache.store.CacheStore.complete)
    * [items](#lauschkiste.modules.cache.store.CacheStore.items)
    * [set\_rate](#lauschkiste.modules.cache.store.CacheStore.set_rate)
* [lauschkiste.modules.cache.manager](#lauschkiste.modules.cache.manager)
* [lauschkiste.modules.cache.worker](#lauschkiste.modules.cache.worker)
  * [Download](#lauschkiste.modules.cache.worker.Download)
    * [fetch](#lauschkiste.modules.cache.worker.Download.fetch)
* [lauschkiste.modules.timers](#lauschkiste.modules.timers)
* [lauschkiste.modules.timers.module](#lauschkiste.modules.timers.module)
  * [Timers](#lauschkiste.modules.timers.module.Timers)
    * [list\_timers](#lauschkiste.modules.timers.module.Timers.list_timers)
    * [start\_timer](#lauschkiste.modules.timers.module.Timers.start_timer)
    * [cancel](#lauschkiste.modules.timers.module.Timers.cancel)
    * [toggle](#lauschkiste.modules.timers.module.Timers.toggle)
* [lauschkiste.modules](#lauschkiste.modules)
* [lauschkiste.modules.jingle](#lauschkiste.modules.jingle)
* [lauschkiste.modules.jingle.module](#lauschkiste.modules.jingle.module)
  * [sound\_path](#lauschkiste.modules.jingle.module.sound_path)
  * [Jingle](#lauschkiste.modules.jingle.module.Jingle)
    * [play](#lauschkiste.modules.jingle.module.Jingle.play)
* [lauschkiste.modules.system.restart](#lauschkiste.modules.system.restart)
  * [started\_again](#lauschkiste.modules.system.restart.started_again)
  * [starts\_again](#lauschkiste.modules.system.restart.starts_again)
* [lauschkiste.modules.system](#lauschkiste.modules.system)
* [lauschkiste.modules.system.module](#lauschkiste.modules.system.module)
  * [cpu\_temperature](#lauschkiste.modules.system.module.cpu_temperature)
  * [ip\_addresses](#lauschkiste.modules.system.module.ip_addresses)
  * [own\_unit](#lauschkiste.modules.system.module.own_unit)
  * [System](#lauschkiste.modules.system.module.System)
    * [log](#lauschkiste.modules.system.module.System.log)
    * [get\_info](#lauschkiste.modules.system.module.System.get_info)
    * [get\_health](#lauschkiste.modules.system.module.System.get_health)
    * [get\_ip\_addresses](#lauschkiste.modules.system.module.System.get_ip_addresses)
    * [say\_my\_ip](#lauschkiste.modules.system.module.System.say_my_ip)
    * [restart\_service](#lauschkiste.modules.system.module.System.restart_service)
    * [get\_log](#lauschkiste.modules.system.module.System.get_log)
    * [get\_app\_settings](#lauschkiste.modules.system.module.System.get_app_settings)
    * [set\_app\_settings](#lauschkiste.modules.system.module.System.set_app_settings)
    * [noop](#lauschkiste.modules.system.module.System.noop)
* [lauschkiste.modules.library](#lauschkiste.modules.library)
* [lauschkiste.modules.library.source](#lauschkiste.modules.library.source)
  * [LibrarySource](#lauschkiste.modules.library.source.LibrarySource)
    * [describe](#lauschkiste.modules.library.source.LibrarySource.describe)
    * [list\_items](#lauschkiste.modules.library.source.LibrarySource.list_items)
    * [cover](#lauschkiste.modules.library.source.LibrarySource.cover)
* [lauschkiste.modules.library.module](#lauschkiste.modules.library.module)
  * [source\_of](#lauschkiste.modules.library.module.source_of)
  * [song\_from\_source](#lauschkiste.modules.library.module.song_from_source)
  * [Library](#lauschkiste.modules.library.module.Library)
    * [list\_entries](#lauschkiste.modules.library.module.Library.list_entries)
    * [create\_folder](#lauschkiste.modules.library.module.Library.create_folder)
    * [delete\_entries](#lauschkiste.modules.library.module.Library.delete_entries)
    * [refresh](#lauschkiste.modules.library.module.Library.refresh)
    * [list\_sources](#lauschkiste.modules.library.module.Library.list_sources)
    * [list\_items](#lauschkiste.modules.library.module.Library.list_items)
    * [list\_songs](#lauschkiste.modules.library.module.Library.list_songs)
    * [list\_folder\_songs](#lauschkiste.modules.library.module.Library.list_folder_songs)
    * [get\_song](#lauschkiste.modules.library.module.Library.get_song)
    * [search](#lauschkiste.modules.library.module.Library.search)
    * [get\_song\_cover](#lauschkiste.modules.library.module.Library.get_song_cover)
    * [get\_album\_cover](#lauschkiste.modules.library.module.Library.get_album_cover)
    * [get\_image\_cover](#lauschkiste.modules.library.module.Library.get_image_cover)
    * [flush\_covers](#lauschkiste.modules.library.module.Library.flush_covers)
* [lauschkiste.modules.library.files](#lauschkiste.modules.library.files)
  * [LibraryError](#lauschkiste.modules.library.files.LibraryError)
  * [resolve\_library\_path](#lauschkiste.modules.library.files.resolve_library_path)
  * [UploadSession](#lauschkiste.modules.library.files.UploadSession)
  * [MusicLibrary](#lauschkiste.modules.library.files.MusicLibrary)
* [lauschkiste.modules.library.covers](#lauschkiste.modules.library.covers)
  * [CoverCache](#lauschkiste.modules.library.covers.CoverCache)
    * [cover\_for](#lauschkiste.modules.library.covers.CoverCache.cover_for)
    * [image\_for](#lauschkiste.modules.library.covers.CoverCache.image_for)
* [lauschkiste.modules.library.folder\_playlist](#lauschkiste.modules.library.folder_playlist)
  * [TYPE\_DECODE](#lauschkiste.modules.library.folder_playlist.TYPE_DECODE)
  * [PlaylistCollector](#lauschkiste.modules.library.folder_playlist.PlaylistCollector)
    * [\_\_init\_\_](#lauschkiste.modules.library.folder_playlist.PlaylistCollector.__init__)
    * [set\_exclusion\_endings](#lauschkiste.modules.library.folder_playlist.PlaylistCollector.set_exclusion_endings)
    * [get\_directory\_content](#lauschkiste.modules.library.folder_playlist.PlaylistCollector.get_directory_content)
    * [parse](#lauschkiste.modules.library.folder_playlist.PlaylistCollector.parse)
* [lauschkiste.modules.library.watch](#lauschkiste.modules.library.watch)
  * [Snapshot](#lauschkiste.modules.library.watch.Snapshot)
  * [snapshot](#lauschkiste.modules.library.watch.snapshot)
  * [Inotify](#lauschkiste.modules.library.watch.Inotify)
    * [wait](#lauschkiste.modules.library.watch.Inotify.wait)
  * [FolderWatcher](#lauschkiste.modules.library.watch.FolderWatcher)
* [lauschkiste.modules.library.index](#lauschkiste.modules.library.index)
  * [read\_tags](#lauschkiste.modules.library.index.read_tags)
  * [LibraryIndex](#lauschkiste.modules.library.index.LibraryIndex)
    * [relative](#lauschkiste.modules.library.index.LibraryIndex.relative)
    * [scan](#lauschkiste.modules.library.index.LibraryIndex.scan)
    * [albums](#lauschkiste.modules.library.index.LibraryIndex.albums)
* [lauschkiste.modules.audiobooks](#lauschkiste.modules.audiobooks)
* [lauschkiste.modules.audiobooks.source](#lauschkiste.modules.audiobooks.source)
  * [AudiobookSource](#lauschkiste.modules.audiobooks.source.AudiobookSource)
    * [list\_books](#lauschkiste.modules.audiobooks.source.AudiobookSource.list_books)
    * [files](#lauschkiste.modules.audiobooks.source.AudiobookSource.files)
    * [title](#lauschkiste.modules.audiobooks.source.AudiobookSource.title)
    * [position](#lauschkiste.modules.audiobooks.source.AudiobookSource.position)
    * [set\_finished](#lauschkiste.modules.audiobooks.source.AudiobookSource.set_finished)
* [lauschkiste.modules.audiobooks.module](#lauschkiste.modules.audiobooks.module)
  * [Audiobook](#lauschkiste.modules.audiobooks.module.Audiobook)
    * [availability](#lauschkiste.modules.audiobooks.module.Audiobook.availability)
    * [hidden](#lauschkiste.modules.audiobooks.module.Audiobook.hidden)
    * [custom\_title](#lauschkiste.modules.audiobooks.module.Audiobook.custom_title)
  * [Chapter](#lauschkiste.modules.audiobooks.module.Chapter)
    * [file](#lauschkiste.modules.audiobooks.module.Chapter.file)
    * [tag\_title](#lauschkiste.modules.audiobooks.module.Chapter.tag_title)
  * [ChapterEdit](#lauschkiste.modules.audiobooks.module.ChapterEdit)
    * [title](#lauschkiste.modules.audiobooks.module.ChapterEdit.title)
  * [AudiobookDetails](#lauschkiste.modules.audiobooks.module.AudiobookDetails)
    * [custom\_cover](#lauschkiste.modules.audiobooks.module.AudiobookDetails.custom_cover)
  * [Audiobooks](#lauschkiste.modules.audiobooks.module.Audiobooks)
    * [list\_books](#lauschkiste.modules.audiobooks.module.Audiobooks.list_books)
    * [get\_book](#lauschkiste.modules.audiobooks.module.Audiobooks.get_book)
    * [play](#lauschkiste.modules.audiobooks.module.Audiobooks.play)
    * [hide\_from\_continue](#lauschkiste.modules.audiobooks.module.Audiobooks.hide_from_continue)
    * [restart](#lauschkiste.modules.audiobooks.module.Audiobooks.restart)
    * [set\_finished](#lauschkiste.modules.audiobooks.module.Audiobooks.set_finished)
    * [set\_title](#lauschkiste.modules.audiobooks.module.Audiobooks.set_title)
    * [edit\_book](#lauschkiste.modules.audiobooks.module.Audiobooks.edit_book)
    * [remove\_cover](#lauschkiste.modules.audiobooks.module.Audiobooks.remove_cover)
* [lauschkiste.modules.cards](#lauschkiste.modules.cards)
* [lauschkiste.modules.cards.module](#lauschkiste.modules.cards.module)
  * [Cards](#lauschkiste.modules.cards.module.Cards)
    * [list\_cards](#lauschkiste.modules.cards.module.Cards.list_cards)
    * [get\_card](#lauschkiste.modules.cards.module.Cards.get_card)
    * [register\_card](#lauschkiste.modules.cards.module.Cards.register_card)
    * [delete\_card](#lauschkiste.modules.cards.module.Cards.delete_card)
* [lauschkiste.modules.time\_limits.rules](#lauschkiste.modules.time_limits.rules)
  * [quiet\_until](#lauschkiste.modules.time_limits.rules.quiet_until)
  * [limit\_seconds](#lauschkiste.modules.time_limits.rules.limit_seconds)
* [lauschkiste.modules.time\_limits](#lauschkiste.modules.time_limits)
* [lauschkiste.modules.time\_limits.module](#lauschkiste.modules.time_limits.module)
  * [SETTLE\_SEC](#lauschkiste.modules.time_limits.module.SETTLE_SEC)
  * [TimeLimitStatus](#lauschkiste.modules.time_limits.module.TimeLimitStatus)
    * [enabled](#lauschkiste.modules.time_limits.module.TimeLimitStatus.enabled)
    * [clock\_ok](#lauschkiste.modules.time_limits.module.TimeLimitStatus.clock_ok)
    * [reason](#lauschkiste.modules.time_limits.module.TimeLimitStatus.reason)
    * [until](#lauschkiste.modules.time_limits.module.TimeLimitStatus.until)
  * [clock\_synchronized](#lauschkiste.modules.time_limits.module.clock_synchronized)
  * [TimeLimits](#lauschkiste.modules.time_limits.module.TimeLimits)
    * [evaluate](#lauschkiste.modules.time_limits.module.TimeLimits.evaluate)
    * [status](#lauschkiste.modules.time_limits.module.TimeLimits.status)
    * [allow](#lauschkiste.modules.time_limits.module.TimeLimits.allow)
    * [reset\_today](#lauschkiste.modules.time_limits.module.TimeLimits.reset_today)
* [lauschkiste.modules.hardware](#lauschkiste.modules.hardware)
* [lauschkiste.modules.hardware.module](#lauschkiste.modules.hardware.module)
  * [Claim](#lauschkiste.modules.hardware.module.Claim)
  * [Note](#lauschkiste.modules.hardware.module.Note)
  * [Device](#lauschkiste.modules.hardware.module.Device)
    * [describe](#lauschkiste.modules.hardware.module.Device.describe)
    * [pin\_id](#lauschkiste.modules.hardware.module.Device.pin_id)
    * [gpio\_line](#lauschkiste.modules.hardware.module.Device.gpio_line)
    * [boot\_pending](#lauschkiste.modules.hardware.module.Device.boot_pending)
  * [Hardware](#lauschkiste.modules.hardware.module.Hardware)
    * [get\_state](#lauschkiste.modules.hardware.module.Hardware.get_state)
    * [pin\_options](#lauschkiste.modules.hardware.module.Hardware.pin_options)
    * [gpio\_line](#lauschkiste.modules.hardware.module.Hardware.gpio_line)
    * [shutdown](#lauschkiste.modules.hardware.module.Hardware.shutdown)
    * [reboot](#lauschkiste.modules.hardware.module.Hardware.reboot)
* [lauschkiste.modules.rfid.readerbase](#lauschkiste.modules.rfid.readerbase)
  * [ReaderBaseClass](#lauschkiste.modules.rfid.readerbase.ReaderBaseClass)
* [lauschkiste.modules.rfid](#lauschkiste.modules.rfid)
* [lauschkiste.modules.rfid.module](#lauschkiste.modules.rfid.module)
  * [ReaderDriver](#lauschkiste.modules.rfid.module.ReaderDriver)
    * [create\_reader](#lauschkiste.modules.rfid.module.ReaderDriver.create_reader)
  * [ReaderSetting](#lauschkiste.modules.rfid.module.ReaderSetting)
  * [CardDetected](#lauschkiste.modules.rfid.module.CardDetected)
    * [learned](#lauschkiste.modules.rfid.module.CardDetected.learned)
  * [CardRemovalTimer](#lauschkiste.modules.rfid.module.CardRemovalTimer)
  * [Rfid](#lauschkiste.modules.rfid.module.Rfid)
    * [claims](#lauschkiste.modules.rfid.module.Rfid.claims)
    * [resolve\_config\_action](#lauschkiste.modules.rfid.module.Rfid.resolve_config_action)
    * [learn](#lauschkiste.modules.rfid.module.Rfid.learn)
    * [stop\_learning](#lauschkiste.modules.rfid.module.Rfid.stop_learning)
    * [list\_readers](#lauschkiste.modules.rfid.module.Rfid.list_readers)
* [lauschkiste.modules.display](#lauschkiste.modules.display)
* [lauschkiste.modules.display.module](#lauschkiste.modules.display.module)
  * [Backlight](#lauschkiste.modules.display.module.Backlight)
  * [Evdev](#lauschkiste.modules.display.module.Evdev)
    * [read](#lauschkiste.modules.display.module.Evdev.read)
  * [Display](#lauschkiste.modules.display.module.Display)
    * [get\_state](#lauschkiste.modules.display.module.Display.get_state)
    * [wake](#lauschkiste.modules.display.module.Display.wake)
    * [sleep](#lauschkiste.modules.display.module.Display.sleep)
* [lauschkiste.modules.radio](#lauschkiste.modules.radio)
* [lauschkiste.modules.radio.module](#lauschkiste.modules.radio.module)
  * [Radio](#lauschkiste.modules.radio.module.Radio)
    * [list\_stations](#lauschkiste.modules.radio.module.Radio.list_stations)
    * [add\_station](#lauschkiste.modules.radio.module.Radio.add_station)
    * [update\_station](#lauschkiste.modules.radio.module.Radio.update_station)
    * [delete\_station](#lauschkiste.modules.radio.module.Radio.delete_station)
    * [list\_directories](#lauschkiste.modules.radio.module.Radio.list_directories)
    * [search](#lauschkiste.modules.radio.module.Radio.search)
    * [top](#lauschkiste.modules.radio.module.Radio.top)
    * [import\_playlist](#lauschkiste.modules.radio.module.Radio.import_playlist)
    * [export\_playlist](#lauschkiste.modules.radio.module.Radio.export_playlist)
    * [play](#lauschkiste.modules.radio.module.Radio.play)
    * [forget\_recent](#lauschkiste.modules.radio.module.Radio.forget_recent)
* [lauschkiste.modules.radio.models](#lauschkiste.modules.radio.models)
  * [Station](#lauschkiste.modules.radio.models.Station)
    * [last\_played](#lauschkiste.modules.radio.models.Station.last_played)
  * [StationHit](#lauschkiste.modules.radio.models.StationHit)
    * [added](#lauschkiste.modules.radio.models.StationHit.added)
  * [SearchResult](#lauschkiste.modules.radio.models.SearchResult)
    * [errors](#lauschkiste.modules.radio.models.SearchResult.errors)
  * [RadioDirectory](#lauschkiste.modules.radio.models.RadioDirectory)
    * [search](#lauschkiste.modules.radio.models.RadioDirectory.search)
    * [top](#lauschkiste.modules.radio.models.RadioDirectory.top)
* [lauschkiste.modules.radio.playlist](#lauschkiste.modules.radio.playlist)
  * [parse\_stations](#lauschkiste.modules.radio.playlist.parse_stations)
  * [render\_m3u](#lauschkiste.modules.radio.playlist.render_m3u)
  * [streams\_in\_playlist](#lauschkiste.modules.radio.playlist.streams_in_playlist)
* [lauschkiste.modules.player](#lauschkiste.modules.player)
* [lauschkiste.modules.player.module](#lauschkiste.modules.player.module)
  * [TRACKED\_KINDS](#lauschkiste.modules.player.module.TRACKED_KINDS)
  * [Player](#lauschkiste.modules.player.module.Player)
    * [play](#lauschkiste.modules.player.module.Player.play)
    * [pause](#lauschkiste.modules.player.module.Player.pause)
    * [toggle](#lauschkiste.modules.player.module.Player.toggle)
    * [next](#lauschkiste.modules.player.module.Player.next)
    * [prev](#lauschkiste.modules.player.module.Player.prev)
    * [stop\_playback](#lauschkiste.modules.player.module.Player.stop_playback)
    * [seek](#lauschkiste.modules.player.module.Player.seek)
    * [shuffle](#lauschkiste.modules.player.module.Player.shuffle)
    * [repeat](#lauschkiste.modules.player.module.Player.repeat)
    * [jump](#lauschkiste.modules.player.module.Player.jump)
    * [set\_speed](#lauschkiste.modules.player.module.Player.set_speed)
    * [get\_queue](#lauschkiste.modules.player.module.Player.get_queue)
    * [stop\_after\_current](#lauschkiste.modules.player.module.Player.stop_after_current)
    * [rewind](#lauschkiste.modules.player.module.Player.rewind)
    * [resume](#lauschkiste.modules.player.module.Player.resume)
    * [play\_folder](#lauschkiste.modules.player.module.Player.play_folder)
    * [play\_card](#lauschkiste.modules.player.module.Player.play_card)
    * [play\_single](#lauschkiste.modules.player.module.Player.play_single)
    * [play\_album](#lauschkiste.modules.player.module.Player.play_album)
    * [play\_files](#lauschkiste.modules.player.module.Player.play_files)
    * [playerstatus](#lauschkiste.modules.player.module.Player.playerstatus)
    * [get\_volume](#lauschkiste.modules.player.module.Player.get_volume)
    * [set\_volume](#lauschkiste.modules.player.module.Player.set_volume)
    * [list\_backends](#lauschkiste.modules.player.module.Player.list_backends)
    * [get\_active\_backend](#lauschkiste.modules.player.module.Player.get_active_backend)
    * [get\_default\_backend](#lauschkiste.modules.player.module.Player.get_default_backend)
    * [select\_backend](#lauschkiste.modules.player.module.Player.select_backend)
* [lauschkiste.modules.player.audio\_output](#lauschkiste.modules.player.audio_output)
  * [volume\_gain](#lauschkiste.modules.player.audio_output.volume_gain)
  * [scale\_gain](#lauschkiste.modules.player.audio_output.scale_gain)
  * [scale\_volume](#lauschkiste.modules.player.audio_output.scale_volume)
  * [AudioSink](#lauschkiste.modules.player.audio_output.AudioSink)
    * [close](#lauschkiste.modules.player.audio_output.AudioSink.close)
  * [PortAudioSink](#lauschkiste.modules.player.audio_output.PortAudioSink)
    * [LATENCY](#lauschkiste.modules.player.audio_output.PortAudioSink.LATENCY)
    * [CHUNK\_SECONDS](#lauschkiste.modules.player.audio_output.PortAudioSink.CHUNK_SECONDS)
    * [LEAD\_IN\_SECONDS](#lauschkiste.modules.player.audio_output.PortAudioSink.LEAD_IN_SECONDS)
  * [play\_file](#lauschkiste.modules.player.audio_output.play_file)
* [lauschkiste.modules.player.status](#lauschkiste.modules.player.status)
  * [PlaybackContext](#lauschkiste.modules.player.status.PlaybackContext)
    * [image](#lauschkiste.modules.player.status.PlaybackContext.image)
    * [cover](#lauschkiste.modules.player.status.PlaybackContext.cover)
    * [titles](#lauschkiste.modules.player.status.PlaybackContext.titles)
  * [PlayerStatus](#lauschkiste.modules.player.status.PlayerStatus)
    * [name](#lauschkiste.modules.player.status.PlayerStatus.name)
    * [genre](#lauschkiste.modules.player.status.PlayerStatus.genre)
    * [ended](#lauschkiste.modules.player.status.PlayerStatus.ended)
  * [status\_from\_backend](#lauschkiste.modules.player.status.status_from_backend)
* [lauschkiste.modules.player.coordinator](#lauschkiste.modules.player.coordinator)
  * [PlayerCoordinator](#lauschkiste.modules.player.coordinator.PlayerCoordinator)
    * [\_\_init\_\_](#lauschkiste.modules.player.coordinator.PlayerCoordinator.__init__)
    * [register\_backend](#lauschkiste.modules.player.coordinator.PlayerCoordinator.register_backend)
    * [set\_default\_backend](#lauschkiste.modules.player.coordinator.PlayerCoordinator.set_default_backend)
    * [select\_backend](#lauschkiste.modules.player.coordinator.PlayerCoordinator.select_backend)
    * [set\_speed](#lauschkiste.modules.player.coordinator.PlayerCoordinator.set_speed)
    * [play\_files](#lauschkiste.modules.player.coordinator.PlayerCoordinator.play_files)
    * [load\_files](#lauschkiste.modules.player.coordinator.PlayerCoordinator.load_files)
* [lauschkiste.modules.player.backends](#lauschkiste.modules.player.backends)
* [lauschkiste.modules.player.backends.local\_audio](#lauschkiste.modules.player.backends.local_audio)
  * [ca\_file](#lauschkiste.modules.player.backends.local_audio.ca_file)
  * [PlayerLocalAudio](#lauschkiste.modules.player.backends.local_audio.PlayerLocalAudio)
    * [set\_level\_callback](#lauschkiste.modules.player.backends.local_audio.PlayerLocalAudio.set_level_callback)
    * [rewind](#lauschkiste.modules.player.backends.local_audio.PlayerLocalAudio.rewind)
    * [load\_files](#lauschkiste.modules.player.backends.local_audio.PlayerLocalAudio.load_files)
* [lauschkiste.modules.player.backends.prefetch](#lauschkiste.modules.player.backends.prefetch)
  * [Prefetch](#lauschkiste.modules.player.backends.prefetch.Prefetch)
    * [wait\_ready](#lauschkiste.modules.player.backends.prefetch.Prefetch.wait_ready)
* [lauschkiste.modules.player.backend](#lauschkiste.modules.player.backend)
  * [PlayerBackend](#lauschkiste.modules.player.backend.PlayerBackend)
    * [set\_status\_callback](#lauschkiste.modules.player.backend.PlayerBackend.set_status_callback)
    * [jump](#lauschkiste.modules.player.backend.PlayerBackend.jump)
    * [stop\_after\_current](#lauschkiste.modules.player.backend.PlayerBackend.stop_after_current)
    * [play\_files](#lauschkiste.modules.player.backend.PlayerBackend.play_files)
  * [LevelMeter](#lauschkiste.modules.player.backend.LevelMeter)
    * [level](#lauschkiste.modules.player.backend.LevelMeter.level)
  * [Resolver](#lauschkiste.modules.player.backend.Resolver)
    * [resolve](#lauschkiste.modules.player.backend.Resolver.resolve)
* [lauschkiste.modules.kiosk](#lauschkiste.modules.kiosk)
* [lauschkiste.modules.kiosk.app](#lauschkiste.modules.kiosk.app)
  * [KioskApp](#lauschkiste.modules.kiosk.app.KioskApp)
    * [directory](#lauschkiste.modules.kiosk.app.KioskApp.directory)
* [lauschkiste.modules.kiosk.module](#lauschkiste.modules.kiosk.module)
  * [HASHED\_ASSETS\_DIR](#lauschkiste.modules.kiosk.module.HASHED_ASSETS_DIR)
  * [Kiosk](#lauschkiste.modules.kiosk.module.Kiosk)
    * [get\_state](#lauschkiste.modules.kiosk.module.Kiosk.get_state)
    * [list\_apps](#lauschkiste.modules.kiosk.module.Kiosk.list_apps)
* [lauschkiste.modules.kiosk.standard](#lauschkiste.modules.kiosk.standard)
  * [KioskStandard](#lauschkiste.modules.kiosk.standard.KioskStandard)
    * [list\_themes](#lauschkiste.modules.kiosk.standard.KioskStandard.list_themes)
* [lauschkiste.modules.input](#lauschkiste.modules.input)
* [lauschkiste.modules.input.module](#lauschkiste.modules.input.module)
  * [Evdev](#lauschkiste.modules.input.module.Evdev)
    * [key\_downs](#lauschkiste.modules.input.module.Evdev.key_downs)
  * [InputDevices](#lauschkiste.modules.input.module.InputDevices)
    * [available\_devices](#lauschkiste.modules.input.module.InputDevices.available_devices)
    * [list\_devices](#lauschkiste.modules.input.module.InputDevices.list_devices)
* [lauschkiste.modules.volume](#lauschkiste.modules.volume)
* [lauschkiste.modules.volume.module](#lauschkiste.modules.volume.module)
  * [PlayerMixer](#lauschkiste.modules.volume.module.PlayerMixer)
  * [PulseMixer](#lauschkiste.modules.volume.module.PulseMixer)
  * [pulse\_sinks](#lauschkiste.modules.volume.module.pulse_sinks)
  * [Volume](#lauschkiste.modules.volume.module.Volume)
    * [get\_volume](#lauschkiste.modules.volume.module.Volume.get_volume)
    * [set\_volume](#lauschkiste.modules.volume.module.Volume.set_volume)
    * [change\_volume](#lauschkiste.modules.volume.module.Volume.change_volume)
    * [mute](#lauschkiste.modules.volume.module.Volume.mute)
    * [list\_sinks](#lauschkiste.modules.volume.module.Volume.list_sinks)
    * [set\_soft\_max\_volume](#lauschkiste.modules.volume.module.Volume.set_soft_max_volume)
    * [get\_outputs](#lauschkiste.modules.volume.module.Volume.get_outputs)
    * [set\_output](#lauschkiste.modules.volume.module.Volume.set_output)
    * [toggle\_output](#lauschkiste.modules.volume.module.Volume.toggle_output)
    * [fade\_out](#lauschkiste.modules.volume.module.Volume.fade_out)
* [lauschkiste.modules.podcasts](#lauschkiste.modules.podcasts)
* [lauschkiste.modules.podcasts.feed](#lauschkiste.modules.podcasts.feed)
  * [parse\_feed](#lauschkiste.modules.podcasts.feed.parse_feed)
  * [finish\_feed](#lauschkiste.modules.podcasts.feed.finish_feed)
* [lauschkiste.modules.podcasts.module](#lauschkiste.modules.podcasts.module)
  * [EpisodeProvider](#lauschkiste.modules.podcasts.module.EpisodeProvider)
  * [Podcasts](#lauschkiste.modules.podcasts.module.Podcasts)
    * [list\_podcasts](#lauschkiste.modules.podcasts.module.Podcasts.list_podcasts)
    * [list\_episodes](#lauschkiste.modules.podcasts.module.Podcasts.list_episodes)
    * [add\_podcast](#lauschkiste.modules.podcasts.module.Podcasts.add_podcast)
    * [update\_podcast](#lauschkiste.modules.podcasts.module.Podcasts.update_podcast)
    * [delete\_podcast](#lauschkiste.modules.podcasts.module.Podcasts.delete_podcast)
    * [refresh](#lauschkiste.modules.podcasts.module.Podcasts.refresh)
    * [list\_directories](#lauschkiste.modules.podcasts.module.Podcasts.list_directories)
    * [search](#lauschkiste.modules.podcasts.module.Podcasts.search)
    * [top](#lauschkiste.modules.podcasts.module.Podcasts.top)
    * [import\_opml](#lauschkiste.modules.podcasts.module.Podcasts.import_opml)
    * [export\_opml](#lauschkiste.modules.podcasts.module.Podcasts.export_opml)
    * [hide\_from\_continue](#lauschkiste.modules.podcasts.module.Podcasts.hide_from_continue)
    * [play](#lauschkiste.modules.podcasts.module.Podcasts.play)
    * [set\_after\_episode](#lauschkiste.modules.podcasts.module.Podcasts.set_after_episode)
    * [set\_heard](#lauschkiste.modules.podcasts.module.Podcasts.set_heard)
* [lauschkiste.modules.podcasts.models](#lauschkiste.modules.podcasts.models)
  * [AfterEpisode](#lauschkiste.modules.podcasts.models.AfterEpisode)
  * [Podcast](#lauschkiste.modules.podcasts.models.Podcast)
    * [hidden](#lauschkiste.modules.podcasts.models.Podcast.hidden)
  * [Episode](#lauschkiste.modules.podcasts.models.Episode)
    * [item](#lauschkiste.modules.podcasts.models.Episode.item)
    * [availability](#lauschkiste.modules.podcasts.models.Episode.availability)
    * [downloadable](#lauschkiste.modules.podcasts.models.Episode.downloadable)
  * [PodcastHit](#lauschkiste.modules.podcasts.models.PodcastHit)
  * [SearchResult](#lauschkiste.modules.podcasts.models.SearchResult)
    * [errors](#lauschkiste.modules.podcasts.models.SearchResult.errors)
  * [PodcastDirectory](#lauschkiste.modules.podcasts.models.PodcastDirectory)
    * [search](#lauschkiste.modules.podcasts.models.PodcastDirectory.search)
    * [top](#lauschkiste.modules.podcasts.models.PodcastDirectory.top)
  * [PodcastFeedSource](#lauschkiste.modules.podcasts.models.PodcastFeedSource)
    * [handles](#lauschkiste.modules.podcasts.models.PodcastFeedSource.handles)
    * [fetch](#lauschkiste.modules.podcasts.models.PodcastFeedSource.fetch)
* [lauschkiste.modules.podcasts.opml](#lauschkiste.modules.podcasts.opml)
  * [normalize\_url](#lauschkiste.modules.podcasts.opml.normalize_url)
  * [parse\_opml](#lauschkiste.modules.podcasts.opml.parse_opml)
  * [render\_opml](#lauschkiste.modules.podcasts.opml.render_opml)

<a id="lauschkiste"></a>

# lauschkiste

<a id="lauschkiste.web_server"></a>

# lauschkiste.web\_server

HTTP and WebSocket API for browser clients.


<a id="lauschkiste.web_server.server"></a>

# lauschkiste.web\_server.server

FastAPI + uvicorn HTTP and WebSocket API server.

The sole browser-facing HTTP/WebSocket bridge. Serves health, the routes of the modules (see
lauschkiste.framework.routes), events-over-websocket and (see lauschkiste.web_server.webapp_static) the webapp's
static build + /logs -- this is the one thing reachable from the LAN, hence `api.bind_address`
defaulting to 0.0.0.0.

Handlers run on a multi-worker executor; each module guards itself (see the contract's threading
model), so a slow call doesn't serialize the rest of the API.


<a id="lauschkiste.web_server.server.default_webapp_build_dir"></a>

#### default\_webapp\_build\_dir

```python
def default_webapp_build_dir() -> Path
```

``api.webapp_dir``, else ``$LAUSCHKISTE_WEBAPP_DIR``, else the web app shipped in the package,

else the build directory of a source checkout.


<a id="lauschkiste.web_server.server.BodySizeLimit"></a>

## BodySizeLimit Objects

```python
class BodySizeLimit()
```

Reject request bodies above ``limit`` bytes with 413 (except for streaming upload paths).


<a id="lauschkiste.web_server.server.KEEP_ALIVE_SEC"></a>

#### KEEP\_ALIVE\_SEC

Longer than browsers keep an idle connection (up to 300 s): a request on one that the server is just closing is lost


<a id="lauschkiste.web_server.server.FastApiServer"></a>

## FastApiServer Objects

```python
class FastApiServer(threading.Thread)
```

Run the browser API on an isolated asyncio event loop.


<a id="lauschkiste.web_server.server.FastApiServer.start_and_wait"></a>

#### start\_and\_wait

```python
def start_and_wait(timeout=120)
```

The timeout only catches a hung start; slow boards (Pi Zero) need well over 5 s.


<a id="lauschkiste.web_server.webapp_static"></a>

# lauschkiste.web\_server.webapp\_static

Serve the built webapp, its fallback pages, and the /logs directory directly from FastAPI.

Serves the webapp's static build, a "build missing"/generic-404 fallback page and a /logs
directory listing. Unknown paths get the 404 page; there is no SPA deep-link fallback to index.html.


<a id="lauschkiste.web_server.webapp_static.HASHED_ASSETS_DIR"></a>

#### HASHED\_ASSETS\_DIR

Vite puts content-hashed files here; a new build gives them new names.


<a id="lauschkiste.web_server.webapp_static.CACHE_NEVER"></a>

#### CACHE\_NEVER

Everything else keeps its name across versions, and packaged files all carry the same

modification time, so neither heuristic caching nor revalidation would notice an update.


<a id="lauschkiste.web_server.webapp_static.register_webapp_routes"></a>

#### register\_webapp\_routes

```python
def register_webapp_routes(app: FastAPI, *, build_dir: Path,
                           logs_dir: Path) -> None
```

Mount the webapp build's static assets, index.html, a generic 404, and /logs. Call once.


<a id="lauschkiste.web_server.events"></a>

# lauschkiste.web\_server.events

Transport-neutral pieces of the browser events-over-websocket bridge (no web framework involved).


<a id="lauschkiste.web_server.events.EventBroker"></a>

## EventBroker Objects

```python
class EventBroker()
```

Maintain browser subscriptions, backed by the shared :class:`lauschkiste.common.publishing.bus.EventBus`.

Register :meth:`publish` as a bus subscriber callback (``bus.register(broker.publish)``); the
bus already delivers `payload=None` for revocations and calls this from whatever thread
published, so no separate transport bridging is needed here.


<a id="lauschkiste.web_server.events.EventBroker.publish"></a>

#### publish

```python
def publish(topic, payload)
```

Bus subscriber callback. `payload=None` means the topic was revoked.


<a id="lauschkiste.web_server.events.parse_subscription_command"></a>

#### parse\_subscription\_command

```python
def parse_subscription_command(command)
```

Validate a decoded events-websocket command.

**Raises**:

- `ValueError`: if the command is not a well-formed subscribe/unsubscribe request

**Returns**:

``(command_type, topics)``

<a id="lauschkiste.daemon"></a>

# lauschkiste.daemon

The daemon: starts the modules and the web server, and stops them in order.


<a id="lauschkiste.daemon.DEFAULT_CONFIG_TEMPLATE"></a>

#### DEFAULT\_CONFIG\_TEMPLATE

Template a missing configuration_file is created from on first run (see Daemon.__init__).


<a id="lauschkiste.daemon.log_active_threads"></a>

#### log\_active\_threads

```python
@atexit.register
def log_active_threads()
```

This functions is registered with atexit very early, meaning it will be run very late. It is the best guess to

evaluate which Threads are still running (and probably shouldn't be)

This function is registered before all the components and their dependencies are loaded


<a id="lauschkiste.daemon.Daemon"></a>

## Daemon Objects

```python
class Daemon()
```

<a id="lauschkiste.daemon.Daemon.signal_handler"></a>

#### signal\_handler

```python
def signal_handler(esignal, frame)
```

Signal handler for orderly shutdown

On first Ctrl-C (or SIGTERM) orderly shutdown procedure is embarked upon. It gets allocated a time-out!
On third Ctrl-C (or SIGTERM), this is interrupted and there will be a hard exit!


<a id="lauschkiste.fastapi_import"></a>

# lauschkiste.fastapi\_import

Start-up helpers for small boards.


<a id="lauschkiste.fastapi_import.import_fastapi"></a>

#### import\_fastapi

```python
def import_fastapi() -> None
```

Import FastAPI with the schemas of its OpenAPI models built on first use instead of now.

They are only needed for ``/openapi.json``; building them at import takes seconds on a Pi Zero.


<a id="lauschkiste.common.statefile"></a>

# lauschkiste.common.statefile

Small state files of core modules (JSON or YAML), written atomically.


<a id="lauschkiste.common.statefile.write_text"></a>

#### write\_text

```python
def write_text(path: Path, text: str) -> None
```

Write ``text`` via a temporary file and rename it, so a crash never leaves a truncated file.


<a id="lauschkiste.common.statefile.StateDict"></a>

## StateDict Objects

```python
class StateDict(dict)
```

A mapping kept in a JSON file: read on creation, written by ``save()`` when it changed.


<a id="lauschkiste.common.paths"></a>

# lauschkiste.common.paths

Where Lauschkiste keeps its data (``LAUSCHKISTE_HOME``) and its packaged resources.

All runtime data lives below one directory::

    $LAUSCHKISTE_HOME/settings/      configuration, card database, library index, status files
    $LAUSCHKISTE_HOME/library/       the library: music/, audiobooks/
    $LAUSCHKISTE_HOME/logs/  cache/  playlists/

Relative paths in the configuration are resolved against ``LAUSCHKISTE_HOME``.


<a id="lauschkiste.common.paths.default_home"></a>

#### default\_home

```python
def default_home() -> Path
```

``~/lauschkiste`` on a Raspberry Pi (visible, easy to reach), else ``$XDG_DATA_HOME/lauschkiste``.


<a id="lauschkiste.common.paths.home"></a>

#### home

```python
def home() -> Path
```

The home: set explicitly, else ``$LAUSCHKISTE_HOME``, else the default home.


<a id="lauschkiste.common.paths.set_home"></a>

#### set\_home

```python
def set_home(path: Union[str, Path, None]) -> None
```

Use ``path`` as home (None: determine it again from the environment).


<a id="lauschkiste.common.paths.resolve"></a>

#### resolve

```python
def resolve(value: Union[str, Path]) -> Path
```

A configured path: absolute or ``~`` as given, relative ones below the home.


<a id="lauschkiste.common.paths.library_dir"></a>

#### library\_dir

```python
def library_dir(configured: Union[str, Path, None] = None) -> Path
```

The library (``library.path``, by default ``library`` in the home).


<a id="lauschkiste.common.paths.resource"></a>

#### resource

```python
def resource(*parts: str) -> Path
```

A file shipped with the package (default settings, sounds, service templates).


<a id="lauschkiste.common.paths.library_root"></a>

#### library\_root

```python
def library_root() -> str
```

The library directory in use, from ``library.path`` of the loaded configuration.


<a id="lauschkiste.common.config"></a>

# lauschkiste.common.config

This module handles global and local configuration data

The concept is that config handler is created and initialized once in the main thread::

    cfg = get_handler('global')
    load_yaml(cfg, 'filename.yaml')

In all other modules (in potentially different threads) the same handler is obtained and used by::

    cfg = get_handler('global')

This eliminates the need to pass an effectively global configuration handler by parameters across the entire design.
Handlers are identified by their name (in the above example *global*)

The function :func:`get_handler` is the main entry point to obtain a new or existing handler.


<a id="lauschkiste.common.config.ConfigHandler"></a>

## ConfigHandler Objects

```python
class ConfigHandler()
```

The configuration handler class

Don't instantiate directly. Always use :func:`get_handler`!

**Threads:**

All threads can read and write to the configuration data.
**Proper thread-safeness must be ensured** by the the thread modifying the data by acquiring the lock
Easiest and best way is to use the context handler::

    with cfg:
       cfg['key'] = 66
       cfg.setndefault('hello', value='world')

For a single function call, this is done implicitly. In this case, there is no need
to explicitly acquire the lock.

Alternatively, you can lock and release manually by using :func:`acquire` and :func:`release`
But be very sure to release the lock even in cases of errors an exceptions!
Else we have a deadlock.

Reading may be done without acquiring a lock. But be aware that when reading multiple values without locking, another
thread may intervene and modify some values in between! So, locking is still recommended.


<a id="lauschkiste.common.config.ConfigHandler.loaded_from"></a>

#### loaded\_from

```python
@property
def loaded_from() -> Optional[str]
```

Property to store filename from which the config was loaded


<a id="lauschkiste.common.config.ConfigHandler.get"></a>

#### get

```python
def get(key, *, default=None)
```

Enforce keyword on default to avoid accidental misuse when actually getn is wanted


<a id="lauschkiste.common.config.ConfigHandler.setdefault"></a>

#### setdefault

```python
def setdefault(key, *, value)
```

Enforce keyword on default to avoid accidental misuse when actually setndefault is wanted


<a id="lauschkiste.common.config.ConfigHandler.getn"></a>

#### getn

```python
def getn(*keys, default=None)
```

Get the value at arbitrary hierarchy depth. Return ``default`` if key not present

The *default* value is returned no matter at which hierarchy level the path aborts.
A hierarchy is considered as any type with a :func:`get` method.


<a id="lauschkiste.common.config.ConfigHandler.setn"></a>

#### setn

```python
def setn(*keys, value, hierarchy_type=None) -> None
```

Set the ``key: value`` pair at arbitrary hierarchy depth

All non-existing hierarchy levels are created.

**Arguments**:

- `keys`: Key hierarchy path through the nested levels
- `value`: The value to set
- `hierarchy_type`: The type for new hierarchy levels. If *None*, the top-level type
is used

<a id="lauschkiste.common.config.ConfigHandler.setndefault"></a>

#### setndefault

```python
def setndefault(*keys, value, hierarchy_type=None)
```

Set the ``key: value`` pair at arbitrary hierarchy depth unless the key already exists

All non-existing hierarchy levels are created.

**Arguments**:

- `keys`: Key hierarchy path through the nested levels
- `value`: The default value to set
- `hierarchy_type`: The type for new hierarchy levels. If *None*, the top-level type
is used

**Returns**:

The actual value or or the default value if key does not exit

<a id="lauschkiste.common.config.ConfigHandler.config_dict"></a>

#### config\_dict

```python
def config_dict(data)
```

Initialize configuration data from dict-like data structure

**Arguments**:

- `data`: configuration data

<a id="lauschkiste.common.config.ConfigHandler.is_modified"></a>

#### is\_modified

```python
def is_modified() -> bool
```

Check if the data has changed since the last load/store

> [!NOTE]
> This relies on the *__str__* representation of the underlying data structure
> In case of ruamel, this ignores comments and only looks at the data


<a id="lauschkiste.common.config.ConfigHandler.clear_modified"></a>

#### clear\_modified

```python
def clear_modified() -> None
```

Sets the current state as new baseline, clearing the is_modified state


<a id="lauschkiste.common.config.ConfigHandler.save"></a>

#### save

```python
def save(only_if_changed: bool = False) -> None
```

Save config back to the file it was loaded from

If you want to save to a different file, use :func:`write_yaml`.


<a id="lauschkiste.common.config.ConfigHandler.load"></a>

#### load

```python
def load(filename: str) -> None
```

Load YAML config file into memory


<a id="lauschkiste.common.config.get_handler"></a>

#### get\_handler

```python
def get_handler(name: str) -> ConfigHandler
```

Get a configuration data handler with the specified name, creating it

if it doesn't yet exit. If created, it is always created empty.

This is the main entry point for obtaining an configuration handler

**Arguments**:

- `name`: Name of the config handler

**Returns**:

`ConfigHandler`: The configuration data handler for *name*

<a id="lauschkiste.common.config.load_yaml"></a>

#### load\_yaml

```python
def load_yaml(cfg: ConfigHandler, filename: str) -> None
```

Load a yaml file into a ConfigHandler

**Arguments**:

- `cfg`: ConfigHandler instance
- `filename`: filename to yaml file

**Returns**:

None

<a id="lauschkiste.common.config.ensure_default_config"></a>

#### ensure\_default\_config

```python
def ensure_default_config(filename: str, template: str) -> None
```

Create `filename` from `template` if it doesn't exist yet (creating parent directories as

needed). Lets a fresh checkout/install start with sensible defaults instead of requiring a
separate install step to have copied the template first.

**Arguments**:

- `filename`: path the config file is expected/wanted at
- `template`: path to the default template to copy from if `filename` is missing

**Returns**:

None

<a id="lauschkiste.common.config.write_yaml"></a>

#### write\_yaml

```python
def write_yaml(cfg: ConfigHandler,
               filename: str,
               only_if_changed: bool = False,
               *args,
               **kwargs) -> None
```

Writes ConfigHandler data to yaml file / sys.stdout

**Arguments**:

- `cfg`: ConfigHandler instance
- `filename`: filename to output file. If *sys.stdout*, output is written to console
- `only_if_changed`: Write file only, if ConfigHandler.is_modified()
- `args`: passed on to yaml.dump(...)
- `kwargs`: passed on to yaml.dump(...)

**Returns**:

None

<a id="lauschkiste.common.publishing"></a>

# lauschkiste.common.publishing

The process-wide event bus. Modules publish through their ``Context``, not directly.


<a id="lauschkiste.common.publishing.get_bus"></a>

#### get\_bus

```python
def get_bus() -> EventBus
```

The shared, thread-safe event bus.


<a id="lauschkiste.common.publishing.bus"></a>

# lauschkiste.common.publishing.bus

Thread-safe in-process pub/sub bus with last-value caching.

`publish()` can be called from any thread (components run in RFID reader threads, timer threads,
etc.); subscriber callbacks are invoked synchronously on the publishing thread, so they must be
fast and must not block. The FastAPI bridge hands off to its own event loop via
`asyncio.run_coroutine_threadsafe` rather than doing any real work in the callback itself.


<a id="lauschkiste.common.publishing.bus.EventBus"></a>

## EventBus Objects

```python
class EventBus()
```

<a id="lauschkiste.common.publishing.bus.EventBus.publish"></a>

#### publish

```python
def publish(topic: str, payload: Optional[Any]) -> None
```

Publish `payload` for `topic`. `payload=None` revokes the topic.


<a id="lauschkiste.common.publishing.bus.EventBus.resend"></a>

#### resend

```python
def resend(topic_prefix: str = '') -> None
```

Re-send all cached topics under `topic_prefix` to every subscriber.


<a id="lauschkiste.common.publishing.bus.EventBus.cache_snapshot"></a>

#### cache\_snapshot

```python
def cache_snapshot() -> Dict[str, Any]
```

A shallow copy of the full last-value cache, for a client that just subscribed.


<a id="lauschkiste.common"></a>

# lauschkiste.common

Helpers used by the framework, the modules and the plugins.


<a id="lauschkiste.common.simplecolors"></a>

# lauschkiste.common.simplecolors

Zero 3rd-party dependency module to add colors to unix terminal output

Yes, there are modules out there to do the same and they have more features.
However, this is low-complexity and has zero dependencies


<a id="lauschkiste.common.simplecolors.Colors"></a>

## Colors Objects

```python
class Colors()
```

Container class for all the colors as constants


<a id="lauschkiste.common.simplecolors.resolve"></a>

#### resolve

```python
def resolve(color_name: str)
```

Resolve a color name into the respective color constant

**Arguments**:

- `color_name`: Name of the color

**Returns**:

color constant

<a id="lauschkiste.common.simplecolors.print"></a>

#### print

```python
def print(color: Colors,
          *values,
          sep=' ',
          end='\n',
          file=sys.stdout,
          flush=False)
```

Drop-in replacement for print with color choice and auto color reset for convenience

Use just as a regular print function, but with first parameter as color


<a id="lauschkiste.common.search_services"></a>

# lauschkiste.common.search\_services

Asking several directories at once and merging what they answer (podcast and radio directories).


<a id="lauschkiste.common.search_services.ask"></a>

#### ask

```python
def ask(directories: Iterable[Tuple[str, Any]], only: Optional[str],
        call: Callable[[Any], List[Row]],
        what: str) -> Tuple[List[Tuple[str, List[Row]]], Dict[str, str]]
```

Ask all directories (or just ``only``) in parallel with ``call(directory)``.

Returns the rows of each directory and, for a directory that failed, why; one failing leaves the others.


<a id="lauschkiste.common.search_services.interleave"></a>

#### interleave

```python
def interleave(answers: List[Tuple[str, List[Row]]],
               key_of: Callable[[Row], str],
               usable: Callable[[Row], bool],
               limit: Optional[int] = None) -> List[Row]
```

One list from the answers: the directories take turns (so that none fills it), duplicates (same ``key_of``)

are dropped, and every row gets the id of the directory it came from as ``directory``.


<a id="lauschkiste.common.continue_hidden"></a>

# lauschkiste.common.continue\_hidden

What was taken off the "continue" list: an item stays off until its progress changes.


<a id="lauschkiste.common.continue_hidden.Dismissed"></a>

## Dismissed Objects

```python
class Dismissed()
```

``key -> marker`` in a JSON file. The marker says how far the item was when it was taken off; an item whose

marker differs from the saved one (it was played on, a new episode came) is back on the list.


<a id="lauschkiste.common.periodic"></a>

# lauschkiste.common.periodic

A function called at a fixed interval from a thread of its own.


<a id="lauschkiste.common.continue_listening"></a>

# lauschkiste.common.continue\_listening

Continue items (audiobooks, podcast episodes) where they stopped.

An item is a list of files played in order through the player. While it plays, its position (file
and seconds) is taken from ``player.status`` and kept in a JSON file; it counts as finished once
its last file has played to the end.


<a id="lauschkiste.common.continue_listening.relative"></a>

#### relative

```python
def relative(file: Optional[str]) -> Optional[str]
```

``file`` relative to the library if it is an absolute path below it.


<a id="lauschkiste.common.continue_listening.PositionStore"></a>

## PositionStore Objects

```python
class PositionStore(Protocol)
```

Where the position of one item is kept when not in the tracker's own file (e.g. on a server).


<a id="lauschkiste.common.continue_listening.ResumeTracker"></a>

## ResumeTracker Objects

```python
class ResumeTracker()
```

Positions of the items of one module, keyed by item id.


<a id="lauschkiste.common.continue_listening.ResumeTracker.__init__"></a>

#### \_\_init\_\_

```python
def __init__(ctx,
             path: Path,
             rewind_sec: float = 10.0,
             save_interval_sec: float = 10.0,
             on_ended: Optional[Callable[[str], None]] = None)
```

``on_ended(key)`` runs in the worker when an item played to its end by itself.


<a id="lauschkiste.common.continue_listening.ResumeTracker.set_finished"></a>

#### set\_finished

```python
def set_finished(key: str, finished: bool) -> None
```

Mark an item as finished or forget it; either way it starts from the beginning next time.


<a id="lauschkiste.common.continue_listening.ResumeTracker.play"></a>

#### play

```python
def play(key: str,
         files: List[str],
         resume: bool = True,
         context: Optional[Dict[str, Any]] = None,
         store: Optional[PositionStore] = None,
         names: Optional[List[str]] = None) -> None
```

Play an item: where it stopped (``resume``), else from the beginning. The item that is

already playing keeps playing, a paused one continues. With a ``store`` the position is read
from and reported to it instead of the tracker's file. ``names`` identify the files in the saved
position when they differ from what is played (a stream and its downloaded copy are the same file).


<a id="lauschkiste.common.gitstate"></a>

# lauschkiste.common.gitstate

The git state of a source checkout.


<a id="lauschkiste.common.gitstate.get_git_state"></a>

#### get\_git\_state

```python
def get_git_state()
```

Git state of the checkout Lauschkiste runs from, or a note that it isn't one (package install).


<a id="lauschkiste.common.logging_setup"></a>

# lauschkiste.common.logging\_setup

## Logger

We use a hierarchical Logger structure based on pythons logging module. It can be finely configured with a yaml file.

The top-level logger is called 'lauschkiste'. In any module you may simple create a child-logger at any hierarchy
level below 'lauschkiste'. It will inherit settings from it's parent logger unless otherwise configured in the yaml file.
Hierarchy separator is the '.'. If the logger already exits, getLogger will return a reference to the same, else it will be
created on the spot.

Example: How to get logger and log away at your heart's content:

    >>> import logging
    >>> logger = logging.getLogger('lauschkiste.awesome_module')
    >>> logger.info('Started general awesomeness aura')

Example: YAML snippet, setting WARNING as default level everywhere and DEBUG for lauschkiste.awesome_module:

    loggers:
      lauschkiste:
        level: WARNING
        handlers: [console, debug_file_handler, error_file_handler]
        propagate: no
      lauschkiste.awesome_module:
        level: DEBUG


> [!NOTE]
> The name (and hierarchy path) of the logger can be arbitrary and must not necessarily match the module name (still makes
> sense).
> There can be multiple loggers per module, e.g. for special classes, to further control the amount of log output


<a id="lauschkiste.common.logging_setup.LogFiles"></a>

#### LogFiles

Which log files are written: none, the warnings and errors only, or everything


<a id="lauschkiste.common.logging_setup.ColorFilter"></a>

## ColorFilter Objects

```python
class ColorFilter(logging.Filter)
```

This filter adds colors to the logger

It adds all colors from simplecolors by using the color name as new keyword,
i.e. use %(colorname)c or {colorname} in the formatter string

It also adds the keyword {levelnameColored} which is an auto-colored drop-in replacement
for the levelname depending on severity.

Don't forget to {reset} the color settings at the end of the string.


<a id="lauschkiste.common.logging_setup.ColorFilter.__init__"></a>

#### \_\_init\_\_

```python
def __init__(enable=True, color_levelname=True)
```

**Arguments**:

- `enable`: Enable the coloring
- `color_levelname`: Enable auto-coloring when using the levelname keyword

<a id="lauschkiste.common.logging_setup.PubStream"></a>

## PubStream Objects

```python
class PubStream()
```

Stream handler wrapper around the publisher for logging.StreamHandler

Allows logging to send all log information (based on logging configuration)
to the Publisher.

> [!CAUTION]
> This can lead to recursions!
> Recursions come up when
> * Publish.send / EventBus.publish also emits logs, which cause a another send, which emits a log,
> which causes a send, ..... `lauschkiste.common.publishing.bus.EventBus` guards against this (caps it at one
> extra level instead of recursing indefinitely), but still avoid triggering it needlessly.
> * Publisher initialization emits logs, which need a Publisher instance to send logs

> [!IMPORTANT]
> To avoid endless recursions: The creation of a Publisher MUST NOT generate any log messages! Nor any of the
> functions in the send-function stack!


<a id="lauschkiste.common.logging_setup.PubStreamHandler"></a>

## PubStreamHandler Objects

```python
class PubStreamHandler(logging.StreamHandler)
```

Wrapper for logging.StreamHandler with stream = PubStream

This serves one purpose: In logger.yaml custom handlers
can be configured (which are automatically instantiated).
Using this Handler, we can output to PubStream whithout
support code to instantiate PubStream keeping this file generic


<a id="lauschkiste.common.logging_setup.FileSwitch"></a>

## FileSwitch Objects

```python
class FileSwitch(logging.Filter)
```

Lets records through to a log file only while that file is switched on.


<a id="lauschkiste.common.logging_setup.set_log_files"></a>

#### set\_log\_files

```python
def set_log_files(mode: str) -> None
```

Switch the log files on or off: 'off', 'errors' (files of handlers at level WARNING or above) or 'all'.


<a id="lauschkiste.runtime"></a>

# lauschkiste.runtime

What is known about the running process: its start, the source it runs from and the signal that stops it.


<a id="lauschkiste.runtime.Runtime"></a>

## Runtime Objects

```python
@dataclass
class Runtime()
```

<a id="lauschkiste.runtime.Runtime.started_at"></a>

#### started\_at

Seconds since the epoch


<a id="lauschkiste.runtime.Runtime.shutdown_signal"></a>

#### shutdown\_signal

The signal that started the shutdown (e.g. ``signal.SIGINT`` for Ctrl-C), None before


<a id="lauschkiste.version"></a>

# lauschkiste.version

<a id="lauschkiste.version.version"></a>

#### version

```python
def version()
```

Return the Lauschkiste version as a string


<a id="lauschkiste.version.version_info"></a>

#### version\_info

```python
def version_info()
```

Return the Lauschkiste version as a tuple of three numbers

If this is a development version, an identifier string will be appended after the third integer.


<a id="lauschkiste.plugin_api"></a>

# lauschkiste.plugin\_api

Everything a plugin may import from Lauschkiste; the rest is internal and can move without notice.

::

    from lauschkiste.plugin_api import Plugin, action, query

Changes here are versioned with the framework contract (``CONTRACT_VERSION``). Core modules do not import this
module. Setup steps of a plugin additionally use ``lauschkiste_cli.setup``.


<a id="lauschkiste.framework"></a>

# lauschkiste.framework

Contract shared by core modules and plugins. See documentation/developers/core-and-plugins.md.


<a id="lauschkiste.framework.context"></a>

# lauschkiste.framework.context

What a module sees of the rest of the system.


<a id="lauschkiste.framework.context.ModuleConfig"></a>

## ModuleConfig Objects

```python
class ModuleConfig()
```

A module's own section of the main config (``<name>`` for core, ``plugins.<name>`` for plugins).


<a id="lauschkiste.framework.context.ModuleProxy"></a>

## ModuleProxy Objects

```python
class ModuleProxy()
```

The contract surface of another module: its operations and extension points.


<a id="lauschkiste.framework.context.Context"></a>

## Context Objects

```python
class Context()
```

<a id="lauschkiste.framework.context.Context.lock"></a>

#### lock

```python
@property
def lock()
```

The module's own lock, for work outside operations (e.g. background threads).

A no-op context manager for ``concurrency = 'threadsafe'`` modules.


<a id="lauschkiste.framework.context.Context.subscribe"></a>

#### subscribe

```python
def subscribe(topic_prefix: str, callback: Callable[[str, Optional[Any]],
                                                    None]) -> None
```

Call ``callback(topic, payload)`` for every event under ``topic_prefix``; payload None = revoked.


<a id="lauschkiste.framework.module"></a>

# lauschkiste.framework.module

Base classes for core modules and plugins.


<a id="lauschkiste.framework.module.Module"></a>

## Module Objects

```python
class Module()
```

Common base of :class:`CoreModule` and :class:`Plugin`. Not subclassed directly.


<a id="lauschkiste.framework.module.Module.concurrency"></a>

#### concurrency

'serialized': every operation runs under a per-module lock. 'threadsafe': no lock.


<a id="lauschkiste.framework.module.Module.settings"></a>

#### settings

The settings of the module's config section, editable through the web app. Field titles and

descriptions are shown; ``Field(json_schema_extra={'widget': 'action'})`` marks an action entry.


<a id="lauschkiste.framework.module.Module.needs"></a>

#### needs

Capabilities that must be provided by the enabled device plugin or another enabled plugin, e.g. ``('i2c',)``.

A module that needs one nobody provides is not started and says why.


<a id="lauschkiste.framework.module.Module.compatible"></a>

#### compatible

```python
@classmethod
def compatible(cls, provided: FrozenSet[str]) -> Optional[str]
```

Whether the module can work here beyond ``needs``: None, or the reason it can't, in plain words.

``provided`` holds the capabilities of the enabled plugins, the device plugin's among them.


<a id="lauschkiste.framework.module.Module.ready"></a>

#### ready

```python
def ready() -> None
```

Called once every module has started, in start order. All actions are available now.


<a id="lauschkiste.framework.module.Module.settings_changed"></a>

#### settings\_changed

```python
def settings_changed(changed: Dict[str, Any]) -> bool
```

Settings were changed through the web app (already in ``ctx.config``). Return True if

they take effect right away, False if Lauschkiste must restart for them.


<a id="lauschkiste.framework.module.Module.extra_routes"></a>

#### extra\_routes

```python
def extra_routes(router) -> None
```

Escape hatch for routes the declarations can't express (e.g. streaming uploads).

Receives a FastAPI ``APIRouter``; paths should live under ``/api/v1/<name>``.


<a id="lauschkiste.framework.module.CoreModule"></a>

## CoreModule Objects

```python
class CoreModule(Module)
```

Always shipped, always running part of Lauschkiste.


<a id="lauschkiste.framework.module.Plugin"></a>

## Plugin Objects

```python
class Plugin(Module)
```

Separately installed, opt-in module. Declares which framework contract it targets.


<a id="lauschkiste.framework.module.Plugin.extras"></a>

#### extras

Extras of the plugin's own package it needs (installed by `lauschctl plugin enable --with-extras`)


<a id="lauschkiste.framework.module.Plugin.title"></a>

#### title

The name shown in the plugin list when no translation exists (default: the plugin's name made readable)


<a id="lauschkiste.framework.module.Plugin.provides"></a>

#### provides

Capabilities it offers other modules, e.g. ``('device', 'gpio', 'i2c')``; only one plugin may provide 'device'


<a id="lauschkiste.framework.module.Plugin.setup_kind"></a>

#### setup\_kind

'peripheral': hardware attached to the machine, proposed by `lauschctl setup` once the device is known


<a id="lauschkiste.framework.module.Plugin.caution"></a>

#### caution

What to be careful about; `lauschctl setup` shows it with the question for the plugin


<a id="lauschkiste.framework.module.Plugin.setup_steps"></a>

#### setup\_steps

```python
@classmethod
def setup_steps(cls) -> list
```

Steps of `lauschctl setup` this plugin brings (``lauschkiste_cli.setup.base.Step`` objects); a device plugin

offers its catalog of options this way. Import the CLI inside the method: the service runs without it.


<a id="lauschkiste.framework.module.Plugin.detect"></a>

#### detect

```python
@classmethod
def detect(cls, read: Callable[[str], Optional[str]]) -> Optional[str]
```

The hardware of this plugin found on this machine (e.g. a device model), or None.

``read(path)`` returns a file's text or None.


<a id="lauschkiste.framework.settings"></a>

# lauschkiste.framework.settings

Module settings: read, validate and store a module's config section through its ``settings`` model.


<a id="lauschkiste.framework.settings.ActionEntry"></a>

## ActionEntry Objects

```python
class ActionEntry(BaseModel)
```

An action with its arguments, as on cards (shown as an action picker in the web app).


<a id="lauschkiste.framework.settings.storage"></a>

#### storage

```python
def storage(handle, cfg) -> tuple
```

(config handler, key path) of a module's settings: its section of the main config, unless the

module keeps them elsewhere (``settings_storage()``).


<a id="lauschkiste.framework.settings.secret_fields"></a>

#### secret\_fields

```python
def secret_fields(model: type) -> Set[str]
```

Fields marked ``json_schema_extra={'secret': True}``: shown as password fields, never sent to the client.


<a id="lauschkiste.framework.settings.current_values"></a>

#### current\_values

```python
def current_values(model: type, section: Any) -> Dict[str, Any]
```

The settings from a config section; invalid or unknown entries fall back to the defaults.


<a id="lauschkiste.framework.settings.SettingsStore"></a>

## SettingsStore Objects

```python
class SettingsStore()
```

Settings of the started modules, written to the main config file right away.


<a id="lauschkiste.framework.snapshots"></a>

# lauschkiste.framework.snapshots

Check or update the stored interface snapshots of the framework, core modules and bundled plugins.

uv run python -m lauschkiste.framework.snapshots            # check (what CI runs via pytest)
uv run python -m lauschkiste.framework.snapshots --update   # write snapshots after a version bump


<a id="lauschkiste.framework.snapshots.check_target"></a>

#### check\_target

```python
def check_target(target: Target) -> Optional[str]
```

Return a problem description, or None when the stored snapshot matches.


<a id="lauschkiste.framework.version"></a>

# lauschkiste.framework.version

<a id="lauschkiste.framework.version.CONTRACT_VERSION"></a>

#### CONTRACT\_VERSION

Version of the framework contract (Module/CoreModule/Plugin, declarations, Context, lifecycle, plugin_api).

Major bump on breaking changes, minor bump on additions. Checked by test/framework snapshots.


<a id="lauschkiste.framework.errors"></a>

# lauschkiste.framework.errors

<a id="lauschkiste.framework.errors.ContractError"></a>

## ContractError Objects

```python
class ContractError(Exception)
```

A module violates the contract (declaration, dependency or version problem).


<a id="lauschkiste.framework.errors.OperationError"></a>

## OperationError Objects

```python
class OperationError(Exception)
```

Raised by an operation to report a client error with an HTTP status and error code.


<a id="lauschkiste.framework.errors.ActionError"></a>

## ActionError Objects

```python
class ActionError(Exception)
```

An action id or its arguments are invalid.


<a id="lauschkiste.framework.plugins"></a>

# lauschkiste.framework.plugins

Installed plugins: their extras, whether those are installed, and enabling them in the config.


<a id="lauschkiste.framework.plugins.readable"></a>

#### readable

```python
def readable(name: str) -> str
```

``podcast_directories`` -> ``Podcast directories``: what is shown for a plugin nobody named.


<a id="lauschkiste.framework.plugins.package_info"></a>

#### package\_info

```python
def package_info(dist) -> Dict[str, Optional[str]]
```

What the package says about itself (author, license, project addresses), for a plugin list or manager.


<a id="lauschkiste.framework.plugins.installed"></a>

#### installed

```python
def installed() -> Dict[str, Any]
```

Entry points of the installed plugins by name.


<a id="lauschkiste.framework.plugins.load"></a>

#### load

```python
def load(ep)
```

(plugin class, None) or (None, reason it can't be imported).


<a id="lauschkiste.framework.plugins.taken_by"></a>

#### taken\_by

```python
def taken_by(cls, others: Iterable[type]) -> Optional[str]
```

The other plugin already providing an exclusive capability of ``cls`` (e.g. the device).


<a id="lauschkiste.framework.plugins.missing_needs"></a>

#### missing\_needs

```python
def missing_needs(cls, others: Iterable[type]) -> List[str]
```

Capabilities ``cls`` needs that none of ``others`` provides.


<a id="lauschkiste.framework.plugins.incompatible"></a>

#### incompatible

```python
def incompatible(cls, others: Iterable[type]) -> Optional[str]
```

The reason ``cls`` says it can't work next to ``others`` (see ``Module.compatible``), None if it can.


<a id="lauschkiste.framework.plugins.blocker"></a>

#### blocker

```python
def blocker(cls, others: Iterable[type]) -> Optional[Dict[str, Any]]
```

Why ``cls`` can't run next to ``others``: ``{'taken_by': name}``, ``{'missing': [...]}`` or

``{'incompatible': reason}``.


<a id="lauschkiste.framework.plugins.why_not_enable"></a>

#### why\_not\_enable

```python
def why_not_enable(cfg, name: str) -> Optional[str]
```

Why the installed plugin ``name`` can't be enabled next to the enabled ones, None if it can.


<a id="lauschkiste.framework.plugins.detected_devices"></a>

#### detected\_devices

```python
def detected_devices(read=read_text) -> List[Dict[str, str]]
```

Installed device plugins whose device this machine is: ``[{'name', 'model'}]``.


<a id="lauschkiste.framework.plugins.plugin_extras"></a>

#### plugin\_extras

```python
def plugin_extras(name: str) -> List[str]
```

Requirements for the extras plugin ``name`` declares, e.g. ``['pkg[gpio]']``.


<a id="lauschkiste.framework.plugins.missing_extras"></a>

#### missing\_extras

```python
def missing_extras(name: str) -> List[str]
```

``plugin_extras(name)`` whose dependencies are not (all) installed in this environment.


<a id="lauschkiste.framework.plugins.find_uv"></a>

#### find\_uv

```python
def find_uv() -> Optional[str]
```

uv, also from ~/.local/bin: a service or a command run directly over SSH does not have that on its PATH.


<a id="lauschkiste.framework.plugins.install_command"></a>

#### install\_command

```python
def install_command(requirements: List[str]) -> List[str]
```

Install into the environment Lauschkiste runs in: uv if available, else pip.


<a id="lauschkiste.framework.plugins.ExtrasInstaller"></a>

## ExtrasInstaller Objects

```python
class ExtrasInstaller()
```

Installs the missing extras of plugins in the background, one plugin at a time.


<a id="lauschkiste.framework.plugins.ExtrasInstaller.start"></a>

#### start

```python
def start(name: str) -> bool
```

Start installing; False if nothing is missing or an installation is running.


<a id="lauschkiste.framework.plugins.set_enabled"></a>

#### set\_enabled

```python
def set_enabled(cfg, name: str, on: bool) -> bool
```

Enable or disable ``name`` in the config (disabling drops its settings); True if it changed.


<a id="lauschkiste.framework.plugins.kind_of"></a>

#### kind\_of

```python
def kind_of(cls, name: str) -> str
```

'device' (the machine), 'hardware' (attached to it, readers included) or 'feature' (everything else).


<a id="lauschkiste.framework.plugins.describe"></a>

#### describe

```python
def describe(
        cfg,
        manager=None,
        installer: Optional[ExtrasInstaller] = None) -> List[Dict[str, Any]]
```

Installed (and enabled but missing) plugins: package, summary, enabled, running, problem, missing extras.


<a id="lauschkiste.framework.plugins.translations"></a>

#### translations

```python
def translations(language: str) -> Dict[str, Any]
```

What the installed plugins ship for ``language``, as part of the web app's translation file.

``<package>/translations/<language>.json`` holds ``{"plugins": {"<plugin>": {"name": ..., "description": ...,
"fields": ...}}}`` for the plugins of the package, ``fields`` shaped like ``settings.fields.<plugin>``.


<a id="lauschkiste.framework.interfaces"></a>

# lauschkiste.framework.interfaces

Interface snapshots of modules and the framework contract, and the rules for version bumps.

A snapshot is a JSON description of everything another module or plugin can rely on. Comparing
the stored snapshot with the current one tells whether a change is compatible (minor bump) or
breaking (major bump). See documentation/developers/core-and-plugins.md, "Versioning".


<a id="lauschkiste.framework.interfaces.format_signature"></a>

#### format\_signature

```python
def format_signature(func) -> str
```

``str(inspect.signature(func))``, but rendering unions the same way on every Python version.


<a id="lauschkiste.framework.declarations"></a>

# lauschkiste.framework.declarations

Declarations a module uses to describe its interface: operations, events, extension points.


<a id="lauschkiste.framework.declarations.OperationSpec"></a>

## OperationSpec Objects

```python
@dataclass(frozen=True)
class OperationSpec()
```

<a id="lauschkiste.framework.declarations.OperationSpec.kind"></a>

#### kind

'action' | 'query'


<a id="lauschkiste.framework.declarations.action"></a>

#### action

```python
def action(func: Optional[Callable] = None,
           *,
           method: str = 'POST',
           path: Optional[str] = None,
           exclusive: bool = True,
           name: Optional[str] = None,
           status_code: Optional[int] = None)
```

Declare a state-changing operation: REST route, card action and in-process call.

``name`` overrides the operation name (default: the method name), e.g. where the method name
would clash with the lifecycle methods ``start``/``stop``/``ready``. ``status_code`` replaces
the default HTTP status of a successful call (200, or 204 without a result).


<a id="lauschkiste.framework.declarations.query"></a>

#### query

```python
def query(func: Optional[Callable] = None,
          *,
          path: Optional[str] = None,
          exclusive: bool = True,
          name: Optional[str] = None)
```

Declare a read-only operation: GET route and in-process call, not card-triggerable.


<a id="lauschkiste.framework.declarations.EventSpec"></a>

## EventSpec Objects

```python
class EventSpec()
```

A declared event. Published through ``ctx.publish(spec, payload)`` as ``<module>.<name>``.


<a id="lauschkiste.framework.declarations.ExtensionPoint"></a>

## ExtensionPoint Objects

```python
class ExtensionPoint()
```

Named implementations of a protocol, registered by other modules.


<a id="lauschkiste.framework.declarations.ExtensionPoint.on_register"></a>

#### on\_register

```python
def on_register(listener: Callable[[str, Any], None]) -> None
```

Call ``listener(key, implementation)`` for every current and future registration.


<a id="lauschkiste.framework.declarations.ExtensionPointSpec"></a>

## ExtensionPointSpec Objects

```python
class ExtensionPointSpec()
```

Class-level declaration of an extension point; each module instance gets its own registry.


<a id="lauschkiste.framework.declarations.Operation"></a>

## Operation Objects

```python
class Operation()
```

An operation of a module class with its argument model and return type.


<a id="lauschkiste.framework.declarations.Operation.validate_args"></a>

#### validate\_args

```python
def validate_args(args: Optional[dict]) -> dict
```

Validate a mapping of arguments; return the coerced keyword arguments.


<a id="lauschkiste.framework.routes"></a>

# lauschkiste.framework.routes

FastAPI routes generated from module operations, plus ``GET /api/v1/modules``.


<a id="lauschkiste.framework.routes.response_adapter"></a>

#### response\_adapter

```python
def response_adapter(op: Operation) -> TypeAdapter
```

Validates and serializes the return value; built on first use, which keeps start-up fast on small boards.


<a id="lauschkiste.framework.routes.add_response_schemas"></a>

#### add\_response\_schemas

```python
def add_response_schemas(schema: Dict[str, Any], operations) -> Dict[str, Any]
```

Add the operations' return types to an OpenAPI ``schema`` (FastAPI doesn't know them).


<a id="lauschkiste.framework.routes.add_settings_routes"></a>

#### add\_settings\_routes

```python
def add_settings_routes(router: APIRouter, manager: ModuleManager,
                        executor) -> None
```

Settings of the modules and whether a restart is pending.


<a id="lauschkiste.framework.routes.add_plugin_routes"></a>

#### add\_plugin\_routes

```python
def add_plugin_routes(router: APIRouter, manager: ModuleManager,
                      blocking) -> None
```

Installed plugins: list, enable or disable, install missing extras.


<a id="lauschkiste.framework.catalog"></a>

# lauschkiste.framework.catalog

Card-triggerable actions of all started modules, addressed by ``<module>.<action>``.


<a id="lauschkiste.framework.catalog.ActionCatalog"></a>

## ActionCatalog Objects

```python
class ActionCatalog()
```

<a id="lauschkiste.framework.catalog.ActionCatalog.on_input"></a>

#### on\_input

```python
def on_input(listener: Callable[[], None]) -> None
```

Call ``listener()`` whenever a button, card removal or similar configured input runs its action.


<a id="lauschkiste.framework.catalog.ActionCatalog.validate"></a>

#### validate

```python
def validate(action_id: str, args: Optional[dict] = None) -> Dict[str, Any]
```

Check that ``action_id`` exists and ``args`` fit its signature. Returns coerced args.


<a id="lauschkiste.framework.catalog.ActionCatalog.bind"></a>

#### bind

```python
def bind(entry: Any, where: str,
         log: logging.Logger) -> Optional[Callable[[], Any]]
```

A callable running a configured action (``{'action': <id>, 'args': {...}}``), or None

(logged) if the entry is invalid.


<a id="lauschkiste.framework.secrets"></a>

# lauschkiste.framework.secrets

Secrets (API keys, passwords) of modules, kept apart from the main configuration.

They live in ``secrets.yaml`` next to the configuration file, readable for the user only, under the
same key path as the setting (``plugins.<name>.<key>``). Modules read them through ``ctx.config`` as
if they were ordinary settings; the main configuration, which people share and back up, never holds them.


<a id="lauschkiste.framework.secrets.SecretStore"></a>

## SecretStore Objects

```python
class SecretStore()
```

<a id="lauschkiste.framework.secrets.SecretStore.set"></a>

#### set

```python
def set(*keys: str, value: Any) -> None
```

Store a value and write the file; an empty value removes it.


<a id="lauschkiste.framework.manager"></a>

# lauschkiste.framework.manager

Discovers, orders, starts and stops core modules and enabled plugins.


<a id="lauschkiste.framework.manager.discover_plugins"></a>

#### discover\_plugins

```python
def discover_plugins() -> Dict[str, Callable[[], type]]
```

Installed plugins by entry-point name. Loading (importing) happens only when enabled.


<a id="lauschkiste.framework.manager.ModuleHandle"></a>

## ModuleHandle Objects

```python
class ModuleHandle()
```

A started (or starting) module instance plus its lock and context.


<a id="lauschkiste.framework.manager.ModuleManager"></a>

## ModuleManager Objects

```python
class ModuleManager()
```

<a id="lauschkiste.framework.manager.ModuleManager.__init__"></a>

#### \_\_init\_\_

```python
def __init__(core_modules: Sequence[Type[CoreModule]],
             cfg,
             bus,
             *,
             plugins: Optional[Dict[str, Callable[[], type]]] = None,
             strict: Optional[bool] = None)
```

**Arguments**:

- `core_modules`: core module classes (order doesn't matter, ``requires`` decides)
- `cfg`: the main config handler; plugins are enabled under its ``plugins`` key
- `bus`: the event bus
- `plugins`: installed plugins by name (default: entry points of ``lauschkiste.plugins``)
- `strict`: raise instead of log on invalid events (default: ``$LAUSCHKISTE_STRICT``)

<a id="lauschkiste.core_modules"></a>

# lauschkiste.core\_modules

The core modules the daemon always starts. Order is irrelevant, ``requires`` decides.


<a id="lauschkiste.modules.playlists"></a>

# lauschkiste.modules.playlists

Own lists of songs, made in the web app.


<a id="lauschkiste.modules.playlists.module"></a>

# lauschkiste.modules.playlists.module

The playlists core module: own lists of songs from the music library, made in the web app.

Each playlist is an extended M3U file in ``playlists.folder`` (``playlists`` in the home): its name is the
playlist id, ```PLAYLIST`:`` holds the title, every other line a song (a path in the library or a stream URL).
Renaming a playlist keeps its id, so cards keep playing it.


<a id="lauschkiste.modules.playlists.module.PlaylistSummary"></a>

## PlaylistSummary Objects

```python
class PlaylistSummary(BaseModel)
```

<a id="lauschkiste.modules.playlists.module.PlaylistSummary.duration"></a>

#### duration

None when the duration of a song is not known


<a id="lauschkiste.modules.playlists.module.PlaylistEntry"></a>

## PlaylistEntry Objects

```python
class PlaylistEntry(BaseModel)
```

<a id="lauschkiste.modules.playlists.module.PlaylistEntry.file"></a>

#### file

path in the library or stream URL


<a id="lauschkiste.modules.playlists.module.PlaylistEntry.missing"></a>

#### missing

no longer in the library; skipped when the playlist plays


<a id="lauschkiste.modules.playlists.module.parse_m3u"></a>

#### parse\_m3u

```python
def parse_m3u(text: str, fallback_title: str) -> Tuple[str, List[str]]
```

Title and entries of an M3U playlist.


<a id="lauschkiste.modules.playlists.module.Playlists"></a>

## Playlists Objects

```python
class Playlists(CoreModule)
```

Playlists: own lists of songs from the library; create, change, play, put on a card.


<a id="lauschkiste.modules.playlists.module.Playlists.list_playlists"></a>

#### list\_playlists

```python
@query(path='/')
def list_playlists() -> List[PlaylistSummary]
```

All playlists, by title.


<a id="lauschkiste.modules.playlists.module.Playlists.get_playlist"></a>

#### get\_playlist

```python
@query(path='/playlist')
def get_playlist(playlist: str) -> Playlist
```

A playlist with its songs.


<a id="lauschkiste.modules.playlists.module.Playlists.create"></a>

#### create

```python
@action(path='/', status_code=201)
def create(title: str, files: Optional[List[str]] = None) -> Playlist
```

Create a playlist; its id is derived from the title.


<a id="lauschkiste.modules.playlists.module.Playlists.save"></a>

#### save

```python
@action(method='PUT', path='/{playlist}')
def save(playlist: str,
         title: Optional[str] = None,
         files: Optional[List[str]] = None) -> Playlist
```

Change title and songs (in order) of a playlist; what is left out stays as it is.


<a id="lauschkiste.modules.playlists.module.Playlists.add"></a>

#### add

```python
@action()
def add(playlist: str, files: List[str]) -> Playlist
```

Add songs to the end of a playlist.


<a id="lauschkiste.modules.playlists.module.Playlists.delete"></a>

#### delete

```python
@action(method='DELETE', path='/{playlist}')
def delete(playlist: str) -> None
```

Delete a playlist. Cards playing it stop working.


<a id="lauschkiste.modules.playlists.module.Playlists.play"></a>

#### play

```python
@action()
def play(playlist: str, start: int = 0) -> None
```

Play a playlist from song ``start`` on (shuffle and repeat as set in the player); songs no longer in

the library are skipped.


<a id="lauschkiste.modules.cache"></a>

# lauschkiste.modules.cache

What a content provider tells the cache: the files of an item (``CachePlan``) and how to ask about it.


<a id="lauschkiste.modules.cache.CacheFile"></a>

## CacheFile Objects

```python
class CacheFile(BaseModel)
```

<a id="lauschkiste.modules.cache.CacheFile.size"></a>

#### size

bytes; 0 when the source does not know (the size is then taken from the download)


<a id="lauschkiste.modules.cache.CacheProvider"></a>

## CacheProvider Objects

```python
class CacheProvider(Protocol)
```

<a id="lauschkiste.modules.cache.CacheProvider.plan"></a>

#### plan

```python
def plan(item: str) -> CachePlan
```

The files that make up an item, with the headers to fetch them; raises :class:`OperationError`.


<a id="lauschkiste.modules.cache.CacheProvider.version"></a>

#### version

```python
def version(item: str) -> Optional[str]
```

A value that changes when the server's copy of the item changes (from what is already known; no request).


<a id="lauschkiste.modules.cache.CacheProvider.removable"></a>

#### removable

```python
def removable(item: str) -> bool
```

Whether the item may be removed to make room (for example finished or heard). Never for one in progress.


<a id="lauschkiste.modules.cache.module"></a>

# lauschkiste.modules.cache.module

The cache core module: items of a source (an audiobook, an episode, ...) downloaded to the box.

A plugin or module that can provide content for download registers a provider at ``cache.providers`` under
its source id. The module fetches what the provider's plan lists, in a process of its own with the lowest
priority, keeps the space limit and shows the state.


<a id="lauschkiste.modules.cache.module.Cache"></a>

## Cache Objects

```python
class Cache(CoreModule)
```

Downloads items of a source to the box, so that they play without the network.


<a id="lauschkiste.modules.cache.module.Cache.downloads"></a>

#### downloads

```python
@query(path='/downloads')
def downloads(source: Optional[str] = None) -> Downloads
```

Downloaded and downloading items and the space they use.


<a id="lauschkiste.modules.cache.module.Cache.files"></a>

#### files

```python
@query(path='/files')
def files(source: str, item: str) -> Optional[CachedItem]
```

The files of a complete download (in order), or nothing.


<a id="lauschkiste.modules.cache.module.Cache.cached"></a>

#### cached

```python
@query(path='/cached')
def cached(source: str) -> List[CachedItem]
```

All complete downloads of a source.


<a id="lauschkiste.modules.cache.module.Cache.download"></a>

#### download

```python
@action()
def download(source: str, item: str) -> None
```

Download an item so that it plays without the network.


<a id="lauschkiste.modules.cache.module.Cache.cancel"></a>

#### cancel

```python
@action()
def cancel(source: str, item: str) -> None
```

Stop a download; what was loaded is kept and continued next time.


<a id="lauschkiste.modules.cache.module.Cache.remove"></a>

#### remove

```python
@action()
def remove(source: str, item: str) -> None
```

Delete the downloaded files of an item.


<a id="lauschkiste.modules.cache.store"></a>

# lauschkiste.modules.cache.store

The folder of downloaded items: ``<root>/<source>/<item>/``.


<a id="lauschkiste.modules.cache.store.INTERNAL"></a>

#### INTERNAL

Files of the cache machinery itself; they do not count as used space


<a id="lauschkiste.modules.cache.store.CacheStore"></a>

## CacheStore Objects

```python
class CacheStore()
```

<a id="lauschkiste.modules.cache.store.CacheStore.complete"></a>

#### complete

```python
def complete(source: str, item: str) -> Optional[Dict[str, Any]]
```

The metadata of a complete download whose files are all there, else None.


<a id="lauschkiste.modules.cache.store.CacheStore.items"></a>

#### items

```python
def items(source: Optional[str] = None) -> List[Tuple[str, str]]
```

``(source, item)`` of every folder, complete or not.


<a id="lauschkiste.modules.cache.store.CacheStore.set_rate"></a>

#### set\_rate

```python
def set_rate(kbps: float) -> None
```

The speed limit of the worker in kB/s: 0 none, -1 wait.


<a id="lauschkiste.modules.cache.manager"></a>

# lauschkiste.modules.cache.manager

Runs the worker process for one item after the other.


<a id="lauschkiste.modules.cache.worker"></a>

# lauschkiste.modules.cache.worker

Downloads the files of one item into its folder. Runs as a process of its own, with the lowest priority.

python -m lauschkiste.modules.cache.worker DEST RATE_FILE

``DEST/plan.json`` (readable for the user only, removed when the worker ends) lists the files with their address,
size and request headers. ``RATE_FILE`` holds the speed limit in kB/s (empty or 0: none, -1: wait) and is read
again while downloading. Progress goes to ``DEST/status.json``; files are renamed into place when complete and
``meta.json`` marks the item as complete.


<a id="lauschkiste.modules.cache.worker.Download"></a>

## Download Objects

```python
class Download()
```

<a id="lauschkiste.modules.cache.worker.Download.fetch"></a>

#### fetch

```python
def fetch(url: str, headers: Dict[str, str], target: Path, size: int) -> int
```

Download one file; returns its size. Without a known ``size`` the file is loaded from the start

(a listed size is often wrong) and the length it ends up with counts.


<a id="lauschkiste.modules.timers"></a>

# lauschkiste.modules.timers

Countdowns that run an action, e.g. the sleep timer.


<a id="lauschkiste.modules.timers.module"></a>

# lauschkiste.modules.timers.module

The timers core module: named countdowns that run an action when they expire.

Timers are configured under ``timers:``; each runs an action (``action``/``args``) after
``default_timeout_sec`` unless started with another duration. A timer whose action is not available
(e.g. its plugin is disabled) is listed, but can't be started.

With ``every_start_minutes`` set, the sleep timer starts by itself whenever playback starts and no sleep timer
runs: playback can be started again after it, but always stops after that time.


<a id="lauschkiste.modules.timers.module.Timers"></a>

## Timers Objects

```python
class Timers(CoreModule)
```

Countdown timers that run an action when they expire.


<a id="lauschkiste.modules.timers.module.Timers.list_timers"></a>

#### list\_timers

```python
@query(path='')
def list_timers() -> List[TimerState]
```

All timers with their state.


<a id="lauschkiste.modules.timers.module.Timers.start_timer"></a>

#### start\_timer

```python
@action(name='start', path='/start')
def start_timer(timer: str,
                wait_seconds: Optional[float] = None) -> TimerState
```

Start (or restart) a timer; ``wait_seconds`` defaults to the timer's configured timeout.


<a id="lauschkiste.modules.timers.module.Timers.cancel"></a>

#### cancel

```python
@action(path='/cancel')
def cancel(timer: str) -> TimerState
```

Cancel a running timer.


<a id="lauschkiste.modules.timers.module.Timers.toggle"></a>

#### toggle

```python
@action(path='/toggle')
def toggle(timer: str, wait_seconds: Optional[float] = None) -> TimerState
```

Start the timer if it is not running, cancel it otherwise.


<a id="lauschkiste.modules"></a>

# lauschkiste.modules

What Lauschkiste can do: one folder per core module, named like the module in the settings and the API.

This is code only. The music, audiobooks and settings of a box are in its data directory, see ``lauschkiste.common.paths``.


<a id="lauschkiste.modules.jingle"></a>

# lauschkiste.modules.jingle

Startup and shutdown sounds, and sounds on demand.


<a id="lauschkiste.modules.jingle.module"></a>

# lauschkiste.modules.jingle.module

The jingle core module: startup and shutdown sounds, and playing a sound on demand.


<a id="lauschkiste.modules.jingle.module.sound_path"></a>

#### sound\_path

```python
def sound_path(value: str, key: str = 'startup_sound') -> Path
```

``default``: the packaged sound; anything else: a path (relative ones below the home).


<a id="lauschkiste.modules.jingle.module.Jingle"></a>

## Jingle Objects

```python
class Jingle(CoreModule)
```

Plays the startup sound when the box is switched on and the shutdown sound when it is switched off.


<a id="lauschkiste.modules.jingle.module.Jingle.play"></a>

#### play

```python
@action()
def play(sound: str) -> None
```

Play a sound file (path relative to the home directory or absolute).


<a id="lauschkiste.modules.system.restart"></a>

# lauschkiste.modules.system.restart

Tells a restart from switching the box on or off, so a restart (e.g. after an update at night) makes no sound.

Only for the systemd service. A marker in the runtime directory, which is lost when the box is switched off, tells that
the service ran before; a file on the disk carries the information over a reboot of the box, for one start.


<a id="lauschkiste.modules.system.restart.started_again"></a>

#### started\_again

```python
def started_again() -> bool
```

Whether this start follows a restart of the service or a reboot. Call it once per start: it uses up the flag.


<a id="lauschkiste.modules.system.restart.starts_again"></a>

#### starts\_again

```python
def starts_again() -> bool
```

Whether Lauschkiste is stopped for a restart. In doubt False, as when the box is switched off.


<a id="lauschkiste.modules.system"></a>

# lauschkiste.modules.system

Version, log files, restart and settings of the web app.


<a id="lauschkiste.modules.system.module"></a>

# lauschkiste.modules.system.module

The system core module: version, logs, system information and web app settings.


<a id="lauschkiste.modules.system.module.cpu_temperature"></a>

#### cpu\_temperature

```python
def cpu_temperature() -> Optional[float]
```

CPU temperature in °C from the first thermal zone, None where there is none.


<a id="lauschkiste.modules.system.module.ip_addresses"></a>

#### ip\_addresses

```python
def ip_addresses() -> List[str]
```

Non-loopback IPv4 addresses of this machine.


<a id="lauschkiste.modules.system.module.own_unit"></a>

#### own\_unit

```python
def own_unit(cgroup: str = '/proc/self/cgroup') -> Optional[str]
```

The systemd service this process runs in (e.g. ``lauschkiste.service``), None outside one.


<a id="lauschkiste.modules.system.module.System"></a>

## System Objects

```python
class System(CoreModule)
```

Version information, log files and web app settings.


<a id="lauschkiste.modules.system.module.System.log"></a>

#### log

Published by lauschkiste.common.logging_setup.PubStreamHandler when configured in logger.yaml


<a id="lauschkiste.modules.system.module.System.get_info"></a>

#### get\_info

```python
@query(path='/info')
def get_info() -> SystemInfo
```

Version, git state and start time of Lauschkiste.


<a id="lauschkiste.modules.system.module.System.get_health"></a>

#### get\_health

```python
@query(path='/health')
def get_health() -> SystemHealth
```

CPU temperature (where available) and disk usage of the music library's file system.


<a id="lauschkiste.modules.system.module.System.get_ip_addresses"></a>

#### get\_ip\_addresses

```python
@query(path='/ip-addresses')
def get_ip_addresses() -> IpAddresses
```

IPv4 addresses of this machine.


<a id="lauschkiste.modules.system.module.System.say_my_ip"></a>

#### say\_my\_ip

```python
@action()
def say_my_ip() -> None
```

Speak the IP address (needs espeak).


<a id="lauschkiste.modules.system.module.System.restart_service"></a>

#### restart\_service

```python
@action()
def restart_service() -> None
```

Restart the systemd user service Lauschkiste runs in.


<a id="lauschkiste.modules.system.module.System.get_log"></a>

#### get\_log

```python
@query(path='/log')
def get_log(kind: Literal['debug', 'error'] = 'debug') -> str
```

Content of the debug or error log file of this run.


<a id="lauschkiste.modules.system.module.System.get_app_settings"></a>

#### get\_app\_settings

```python
@query(path='/api/v1/settings')
def get_app_settings() -> AppSettings
```

Web app settings.


<a id="lauschkiste.modules.system.module.System.set_app_settings"></a>

#### set\_app\_settings

```python
@action(method='PUT', path='/api/v1/settings')
def set_app_settings(settings: AppSettingsUpdate) -> None
```

Change web app settings; fields left out stay unchanged.


<a id="lauschkiste.modules.system.module.System.noop"></a>

#### noop

```python
@action()
def noop(message: str = '') -> None
```

Do nothing (logs ``message`` as a warning if given).


<a id="lauschkiste.modules.library"></a>

# lauschkiste.modules.library

The code that manages the library (files, index, tags, cover art); the music itself is in the data directory.


<a id="lauschkiste.modules.library.source"></a>

# lauschkiste.modules.library.source

What a plugin implements to add music from elsewhere to the library.


<a id="lauschkiste.modules.library.source.LibrarySource"></a>

## LibrarySource Objects

```python
class LibrarySource(Protocol)
```

Further music a player backend or plugin can play (e.g. a music server).

A source whose songs are URLs uses the name it is registered under as their scheme (``<name>://...``), so that
the metadata of a playing song is found. Optional: ``search(query)``, songs like those of ``list_songs``.


<a id="lauschkiste.modules.library.source.LibrarySource.describe"></a>

#### describe

```python
def describe() -> Dict[str, Any]
```

``{'id', 'label', 'views': [{'id', 'label', 'kind': 'items'|'folders', 'content_types'}]}``


<a id="lauschkiste.modules.library.source.LibrarySource.list_items"></a>

#### list\_items

```python
def list_items(content_types: Optional[List[str]]) -> List[Dict[str, Any]]
```

Items (albums, playlists, ...) with ``albumartist``, ``album``, ``content_type``, ``content_uri``.


<a id="lauschkiste.modules.library.source.LibrarySource.cover"></a>

#### cover

```python
def cover(song_url: str) -> Optional[str]
```

URL of the song's cover (absolute or relative to the web app), or None.


<a id="lauschkiste.modules.library.module"></a>

# lauschkiste.modules.library.module

The library core module: file management, index, metadata, cover art and library sources.


<a id="lauschkiste.modules.library.module.source_of"></a>

#### source\_of

```python
def source_of(song_url: str, sources) -> Optional[str]
```

The source among ``sources`` (the extension point) a song URL belongs to, or None.


<a id="lauschkiste.modules.library.module.song_from_source"></a>

#### song\_from\_source

```python
def song_from_source(provider: str, data: Dict[str, Any]) -> Song
```

A :class:`Song` from a source's song mapping .


<a id="lauschkiste.modules.library.module.Library"></a>

## Library Objects

```python
class Library(CoreModule)
```

Music library: files, index with metadata, cover art; further sources plug in at ``library.sources``.


<a id="lauschkiste.modules.library.module.Library.list_entries"></a>

#### list\_entries

```python
@query(path='/api/v1/library/entries')
def list_entries(folder: str) -> LibraryEntries
```

Files and folders in a library folder.


<a id="lauschkiste.modules.library.module.Library.create_folder"></a>

#### create\_folder

```python
@action(path='/api/v1/library/folders', status_code=201)
def create_folder(parent: str, name: str) -> CreatedFolder
```

Create a folder in the library.


<a id="lauschkiste.modules.library.module.Library.delete_entries"></a>

#### delete\_entries

```python
@action(method='DELETE', path='/api/v1/library/entries')
def delete_entries(paths: List[str]) -> DeletedEntries
```

Delete files and folders from the library.


<a id="lauschkiste.modules.library.module.Library.refresh"></a>

#### refresh

```python
@action(path='/api/v1/library/refresh')
def refresh() -> ScanStarted
```

Rescan the library (and refresh all other sources).


<a id="lauschkiste.modules.library.module.Library.list_sources"></a>

#### list\_sources

```python
@query(path='/sources')
def list_sources() -> List[SourceInfo]
```

The local library and every registered source, with their views.


<a id="lauschkiste.modules.library.module.Library.list_items"></a>

#### list\_items

```python
@query(path='/items')
def list_items(provider: Optional[str] = None,
               content_types: Optional[List[str]] = None) -> List[LibraryItem]
```

Albums (and other items) of one source or all of them.


<a id="lauschkiste.modules.library.module.Library.list_songs"></a>

#### list\_songs

```python
@query(path='/songs')
def list_songs(albumartist: str,
               album: str,
               content_uri: Optional[str] = None,
               provider: Optional[str] = None) -> List[Song]
```

Songs of an album, in track order.


<a id="lauschkiste.modules.library.module.Library.list_folder_songs"></a>

#### list\_folder\_songs

```python
@query(path='/folder-songs')
def list_folder_songs(folder: str) -> List[Song]
```

Songs of the local library below ``folder``.


<a id="lauschkiste.modules.library.module.Library.get_song"></a>

#### get\_song

```python
@query(path='/song')
def get_song(song_url: str, provider: Optional[str] = None) -> Optional[Song]
```

Metadata of a single song, or null if it is unknown.


<a id="lauschkiste.modules.library.module.Library.search"></a>

#### search

```python
@query(path='/search')
def search(query: str, provider: Optional[str] = None) -> List[Song]
```

Songs matching title, artist or album (local ones also by path), of one source or all of them.


<a id="lauschkiste.modules.library.module.Library.get_song_cover"></a>

#### get\_song\_cover

```python
@query(path='/cover/song')
def get_song_cover(song_url: str, provider: Optional[str] = None) -> CoverArt
```

Cover art URL of a song.


<a id="lauschkiste.modules.library.module.Library.get_album_cover"></a>

#### get\_album\_cover

```python
@query(path='/cover/album')
def get_album_cover(albumartist: str,
                    album: str,
                    content_uri: Optional[str] = None,
                    provider: Optional[str] = None) -> CoverArt
```

Cover art URL of an album (the cover of its first song).


<a id="lauschkiste.modules.library.module.Library.get_image_cover"></a>

#### get\_image\_cover

```python
@query(path='/cover/image')
def get_image_cover(path: str) -> CoverArt
```

Cover art URL of an image file in the local library (e.g. a chosen audiobook cover).


<a id="lauschkiste.modules.library.module.Library.flush_covers"></a>

#### flush\_covers

```python
@action(path='/covers/flush')
def flush_covers() -> None
```

Delete all cached cover art; it is extracted again when needed.


<a id="lauschkiste.modules.library.files"></a>

# lauschkiste.modules.library.files

Safe file operations within the library.


<a id="lauschkiste.modules.library.files.LibraryError"></a>

## LibraryError Objects

```python
class LibraryError(OperationError)
```

An expected library operation failure suitable for an HTTP response.


<a id="lauschkiste.modules.library.files.resolve_library_path"></a>

#### resolve\_library\_path

```python
def resolve_library_path(root,
                         value,
                         *,
                         allow_root=True,
                         require_exists=False)
```

Resolve a relative or internal absolute path without escaping ``root``.


<a id="lauschkiste.modules.library.files.UploadSession"></a>

## UploadSession Objects

```python
class UploadSession()
```

Write one upload to a temporary file and publish it atomically.


<a id="lauschkiste.modules.library.files.MusicLibrary"></a>

## MusicLibrary Objects

```python
class MusicLibrary()
```

Perform validated mutations beneath a lazily resolved library root.


<a id="lauschkiste.modules.library.covers"></a>

# lauschkiste.modules.library.covers

Cover art of songs: embedded pictures (MP3, FLAC, MP4, Ogg) or an image in the song's folder.


<a id="lauschkiste.modules.library.covers.CoverCache"></a>

## CoverCache Objects

```python
class CoverCache()
```

Extracts covers into ``cache_dir`` once; names are content-independent hashes of the source.


<a id="lauschkiste.modules.library.covers.CoverCache.cover_for"></a>

#### cover\_for

```python
def cover_for(song: Path) -> Optional[str]
```

File name in the cache of the song's cover, or None when it has none.


<a id="lauschkiste.modules.library.covers.CoverCache.image_for"></a>

#### image\_for

```python
def image_for(image: Path) -> Optional[str]
```

File name in the cache of an image file, or None when it is missing.


<a id="lauschkiste.modules.library.folder_playlist"></a>

# lauschkiste.modules.library.folder\_playlist

Playlists are build from directory content in the following way:

a directory is parsed and files are added to the playlist in the following way

1. files are added in alphabetic order
2. files ending with ``*.m3u`` are treated as folder playlist. Regular folder processing is suspended and the playlist
   is build solely from the ``*.m3u`` content. Only the alphabetically first ``*.m3u`` is processed. URLs are added verbatim

All files are treated as music files and are added to the playlist, except those:

 * starting with ``.``,
 * not having a file ending, i.e. do not contain a ``.``,
 * ending with ``.txt``,
 * ending with ``.m3u``,
 * ending with one of the excluded file endings in :attr:`PlaylistCollector._exclude_endings`

In recursive mode, the playlist is generated by concatenating all sub-folder playlists. Sub-folders are parsed
in alphabetic order. Symbolic links are being followed. The above rules are enforced on a per-folder bases.
This means, one ``*.m3u`` file per sub-folder is processed (if present).

In ``*.m3u`` files, all lines starting with ``#`` are ignored.


<a id="lauschkiste.modules.library.folder_playlist.TYPE_DECODE"></a>

#### TYPE\_DECODE

Types if file entires in parsed directory


<a id="lauschkiste.modules.library.folder_playlist.PlaylistCollector"></a>

## PlaylistCollector Objects

```python
class PlaylistCollector()
```

Build a playlist from directory(s)

This class is intended to be used with an absolute path to the music library::

    plc = PlaylistCollector('/home/chris/music')
    plc.parse('Traumfaenger')
    print(f"res = {plc}")

But it can also be used with relative paths from current working directory::

    plc = PlaylistCollector('.')
    plc.parse('../../../../music/Traumfaenger')
    print(f"res = {plc}")

The file ending exclusion list :attr:`PlaylistCollector._exclude_endings` is a class variable for performance reasons.
If changed it will affect all instances. For modifications always call :func:`set_exclusion_endings`.


<a id="lauschkiste.modules.library.folder_playlist.PlaylistCollector.__init__"></a>

#### \_\_init\_\_

```python
def __init__(music_library_base_path='/')
```

Initialize the playlist generator with music_library_base_path

**Arguments**:

- `music_library_base_path`: Base path the the music library. This is used to locate the file in the disk
but is omitted when generating the playlist entries. I.e. all files in the playlist are relative to this base dir

<a id="lauschkiste.modules.library.folder_playlist.PlaylistCollector.set_exclusion_endings"></a>

#### set\_exclusion\_endings

```python
@classmethod
def set_exclusion_endings(cls, endings: List[str])
```

Set the class-wide file ending exclusion list

See :attr:`PlaylistCollector._exclude_endings`


<a id="lauschkiste.modules.library.folder_playlist.PlaylistCollector.get_directory_content"></a>

#### get\_directory\_content

```python
def get_directory_content(path='.')
```

Parse the folder ``path`` and create a content list. Depth is always the current level

**Arguments**:

- `path`: Path to folder **relative** to ``music_library_base_path``

**Returns**:

[ { type: 'directory', name: 'Simone', path: '/some/path/to/Simone' }, {...} ]
where type is one of :attr:`TYPE_DECODE`

<a id="lauschkiste.modules.library.folder_playlist.PlaylistCollector.parse"></a>

#### parse

```python
def parse(path='.', recursive=False)
```

Parse the folder ``path`` and create a playlist from its content

**Arguments**:

- `path`: Path to folder **relative** to ``music_library_base_path``
- `recursive`: Parse folder recursivley, or stay in top-level folder

<a id="lauschkiste.modules.library.watch"></a>

# lauschkiste.modules.library.watch

Notice changes to the music folder made outside Lauschkiste (Samba, USB stick, scp).


<a id="lauschkiste.modules.library.watch.Snapshot"></a>

#### Snapshot

Per folder: its own modification time, the sum of its files' sizes, their newest modification time


<a id="lauschkiste.modules.library.watch.snapshot"></a>

#### snapshot

```python
def snapshot(root: str) -> Snapshot
```

State of the folder tree below ``root``; growing files count as changes too.


<a id="lauschkiste.modules.library.watch.Inotify"></a>

## Inotify Objects

```python
class Inotify()
```

Linux inotify on a folder tree: wakes up only when something below it changes.


<a id="lauschkiste.modules.library.watch.Inotify.wait"></a>

#### wait

```python
def wait(timeout: float, wake_fd: int) -> bool
```

True if something changed within ``timeout`` seconds; returns early when ``wake_fd`` is readable.


<a id="lauschkiste.modules.library.watch.FolderWatcher"></a>

## FolderWatcher Objects

```python
class FolderWatcher()
```

Calls ``on_change`` once the tree below ``root()`` changed and then stayed unchanged for one

interval. Uses inotify where available (no work while nothing changes); otherwise, or on file
systems where it can't be set up, it polls.


<a id="lauschkiste.modules.library.index"></a>

# lauschkiste.modules.library.index

SQLite index of the music library: tags and durations read with mutagen.

Songs are keyed by their path relative to the music library root. A scan only re-reads files whose
modification time or size changed.


<a id="lauschkiste.modules.library.index.read_tags"></a>

#### read\_tags

```python
def read_tags(path: Path) -> Dict[str, Any]
```

Title, artist, album, albumartist, track, disc and duration of an audio file (missing: None).


<a id="lauschkiste.modules.library.index.LibraryIndex"></a>

## LibraryIndex Objects

```python
class LibraryIndex()
```

<a id="lauschkiste.modules.library.index.LibraryIndex.relative"></a>

#### relative

```python
def relative(song_url: str) -> Optional[str]
```

``song_url`` (absolute below the root, or relative to it) as index key, else None.


<a id="lauschkiste.modules.library.index.LibraryIndex.scan"></a>

#### scan

```python
def scan() -> ScanResult
```

Bring the index in line with the files on disk. Concurrent calls run one after another.


<a id="lauschkiste.modules.library.index.LibraryIndex.albums"></a>

#### albums

```python
def albums(folder: str = '') -> List[Dict[str, Any]]
```

Albums below ``folder``, grouped by album artist (falling back to the artist) and album title.


<a id="lauschkiste.modules.audiobooks"></a>

# lauschkiste.modules.audiobooks

Audiobooks, continued where they stopped.


<a id="lauschkiste.modules.audiobooks.source"></a>

# lauschkiste.modules.audiobooks.source

What a plugin implements to add audiobooks from elsewhere.


<a id="lauschkiste.modules.audiobooks.source.AudiobookSource"></a>

## AudiobookSource Objects

```python
class AudiobookSource(Protocol)
```

Audiobooks from somewhere else (e.g. a server), registered at ``audiobooks.sources`` under the

source id. Their position is kept by the source, not in ``audiobooks.state_file``.


<a id="lauschkiste.modules.audiobooks.source.AudiobookSource.list_books"></a>

#### list\_books

```python
def list_books() -> List[Dict[str, Any]]
```

The books as mappings with the fields of :class:`Audiobook` (``source`` is added).


<a id="lauschkiste.modules.audiobooks.source.AudiobookSource.files"></a>

#### files

```python
def files(book: str) -> List[str]
```

The track URLs to play, in order; raises :class:`OperationError` if there is no such book.


<a id="lauschkiste.modules.audiobooks.source.AudiobookSource.title"></a>

#### title

```python
def title(book: str) -> str
```

The title shown while it plays.


<a id="lauschkiste.modules.audiobooks.source.AudiobookSource.position"></a>

#### position

```python
def position(book: str) -> Any
```

A ``PositionStore`` for the book.


<a id="lauschkiste.modules.audiobooks.source.AudiobookSource.set_finished"></a>

#### set\_finished

```python
def set_finished(book: str, finished: bool) -> None
```

Mark the book finished or not (either way it starts from the beginning next time).


<a id="lauschkiste.modules.audiobooks.module"></a>

# lauschkiste.modules.audiobooks.module

The audiobooks core module: audiobooks in ``library/audiobooks``, continued where they stopped.

Each folder directly below ``audiobooks`` is one audiobook, its files are the chapters in file name
order. The tags give title, author and cover; a ``book.json`` in the folder, written by the web app,
can set its own title, author, cover image and chapter order and names. The position is kept per
audiobook in ``audiobooks.state_file``; chapters play in order, regardless of shuffle and repeat.


<a id="lauschkiste.modules.audiobooks.module.Audiobook"></a>

## Audiobook Objects

```python
class Audiobook(BaseModel)
```

<a id="lauschkiste.modules.audiobooks.module.Audiobook.availability"></a>

#### availability

'local' (a folder of the library), 'cached' (downloaded from the source) or 'stream' (played over the network)


<a id="lauschkiste.modules.audiobooks.module.Audiobook.hidden"></a>

#### hidden

taken off the "continue" list; it comes back when the book is played on


<a id="lauschkiste.modules.audiobooks.module.Audiobook.custom_title"></a>

#### custom\_title

the title was set in the web app (``book.json``), not taken from the tags


<a id="lauschkiste.modules.audiobooks.module.Chapter"></a>

## Chapter Objects

```python
class Chapter(BaseModel)
```

<a id="lauschkiste.modules.audiobooks.module.Chapter.file"></a>

#### file

path of the file below the book's folder


<a id="lauschkiste.modules.audiobooks.module.Chapter.tag_title"></a>

#### tag\_title

the title from the file's tags


<a id="lauschkiste.modules.audiobooks.module.ChapterEdit"></a>

## ChapterEdit Objects

```python
class ChapterEdit(BaseModel)
```

<a id="lauschkiste.modules.audiobooks.module.ChapterEdit.title"></a>

#### title

empty: the title from the tags


<a id="lauschkiste.modules.audiobooks.module.AudiobookDetails"></a>

## AudiobookDetails Objects

```python
class AudiobookDetails(BaseModel)
```

<a id="lauschkiste.modules.audiobooks.module.AudiobookDetails.custom_cover"></a>

#### custom\_cover

the cover was uploaded in the web app


<a id="lauschkiste.modules.audiobooks.module.Audiobooks"></a>

## Audiobooks Objects

```python
class Audiobooks(CoreModule)
```

Audiobooks: play, continue, start over, mark as finished, edit title, author, cover and chapters.


<a id="lauschkiste.modules.audiobooks.module.Audiobooks.list_books"></a>

#### list\_books

```python
@query(path='/')
def list_books() -> List[Audiobook]
```

All audiobooks with their progress.


<a id="lauschkiste.modules.audiobooks.module.Audiobooks.get_book"></a>

#### get\_book

```python
@query(path='/book')
def get_book(book: str) -> AudiobookDetails
```

A local audiobook with its chapters, for editing.


<a id="lauschkiste.modules.audiobooks.module.Audiobooks.play"></a>

#### play

```python
@action()
def play(book: str, source: str = LOCAL) -> None
```

Play an audiobook where it stopped (from the beginning when it is new or finished).


<a id="lauschkiste.modules.audiobooks.module.Audiobooks.hide_from_continue"></a>

#### hide\_from\_continue

```python
@action()
def hide_from_continue(book: str, source: str = LOCAL) -> None
```

Take an audiobook off the "continue" list until it is played on.


<a id="lauschkiste.modules.audiobooks.module.Audiobooks.restart"></a>

#### restart

```python
@action()
def restart(book: str, source: str = LOCAL) -> None
```

Play an audiobook from the beginning.


<a id="lauschkiste.modules.audiobooks.module.Audiobooks.set_finished"></a>

#### set\_finished

```python
@action()
def set_finished(book: str,
                 finished: bool = True,
                 source: str = LOCAL) -> None
```

Mark an audiobook as finished (or not); either way it starts from the beginning next time.


<a id="lauschkiste.modules.audiobooks.module.Audiobooks.set_title"></a>

#### set\_title

```python
@action()
def set_title(book: str, title: str = '') -> None
```

Give a local audiobook its own title; an empty title goes back to the one from the tags.


<a id="lauschkiste.modules.audiobooks.module.Audiobooks.edit_book"></a>

#### edit\_book

```python
@action()
def edit_book(
        book: str,
        title: str = '',
        author: str = '',
        chapters: Optional[List[ChapterEdit]] = None) -> AudiobookDetails
```

Change title, author and chapters (order and titles) of a local audiobook; empty values go back to

the tags. ``chapters`` lists the files below the book's folder in playing order; files left out follow
in file name order. Without ``chapters`` they stay as they are. Files and folder are not changed.


<a id="lauschkiste.modules.audiobooks.module.Audiobooks.remove_cover"></a>

#### remove\_cover

```python
@action()
def remove_cover(book: str) -> None
```

Go back to the cover from the files.


<a id="lauschkiste.modules.cards"></a>

# lauschkiste.modules.cards

Which card runs which action.


<a id="lauschkiste.modules.cards.module"></a>

# lauschkiste.modules.cards.module

The RFID card database: which action a card triggers.

Entries are stored as ``action: <module>.<action>`` plus named ``args``.


<a id="lauschkiste.modules.cards.module.Cards"></a>

## Cards Objects

```python
class Cards(CoreModule)
```

Card database: register, list and delete cards.


<a id="lauschkiste.modules.cards.module.Cards.list_cards"></a>

#### list\_cards

```python
@query(path='/api/v1/cards')
def list_cards() -> Dict[str, CardInfo]
```

All registered cards with their action and whether it is currently available.


<a id="lauschkiste.modules.cards.module.Cards.get_card"></a>

#### get\_card

```python
@query(path='/api/v1/cards/{card_id}')
def get_card(card_id: str) -> Optional[CardEntry]
```

The card's entry, or null when it is unknown or its action is unavailable.


<a id="lauschkiste.modules.cards.module.Cards.register_card"></a>

#### register\_card

```python
@action(path='/api/v1/cards')
def register_card(card_id: str,
                  action: str,
                  args: Optional[Dict[str, Any]] = None,
                  ignore_same_id_delay: bool = False,
                  ignore_card_removal_action: bool = False,
                  overwrite: bool = False) -> None
```

Register a card to trigger an action.


<a id="lauschkiste.modules.cards.module.Cards.delete_card"></a>

#### delete\_card

```python
@action(method='DELETE', path='/api/v1/cards/{card_id}')
def delete_card(card_id: str) -> None
```

Delete a card.


<a id="lauschkiste.modules.time_limits.rules"></a>

# lauschkiste.modules.time\_limits.rules

The rules of the time limits, without clocks or threads: quiet hours and the allowance of a day.


<a id="lauschkiste.modules.time_limits.rules.quiet_until"></a>

#### quiet\_until

```python
def quiet_until(ranges: Dict[str, Tuple[str, str, str]],
                now: datetime) -> Optional[datetime]
```

When the quiet hours that cover ``now`` end, or None. A range that runs past midnight belongs to the day it

starts on: 19:30-07:00 on weekdays covers Friday evening until Saturday morning.


<a id="lauschkiste.modules.time_limits.rules.limit_seconds"></a>

#### limit\_seconds

```python
def limit_seconds(weekday_minutes: int, weekend_minutes: Optional[int],
                  now: datetime) -> Optional[int]
```

The listening time of the day in seconds; None for no limit.


<a id="lauschkiste.modules.time_limits"></a>

# lauschkiste.modules.time\_limits

Quiet hours and the daily listening time.


<a id="lauschkiste.modules.time_limits.module"></a>

# lauschkiste.modules.time\_limits.module

The time_limits core module: quiet hours and a daily listening limit.

It is off until switched on in the settings::

    time_limits:
      enabled: true
      quiet_hours:
        bedtime: {start: '19:30', end: '07:00', days: every day}
      daily_limit_minutes: 120

Playback that starts in quiet hours is stopped at once. The time something plays is counted per day; when the
limit is reached the sound fades out and the player stops, and playback stays blocked until the next day.
The action ``time_limits.allow`` adds time for today (and lifts quiet hours for that time); put it on a card
for the parents.


<a id="lauschkiste.modules.time_limits.module.SETTLE_SEC"></a>

#### SETTLE\_SEC

after stopping the player the rules are not applied again for this long (the status needs a moment to follow)


<a id="lauschkiste.modules.time_limits.module.TimeLimitStatus"></a>

## TimeLimitStatus Objects

```python
class TimeLimitStatus(BaseModel)
```

<a id="lauschkiste.modules.time_limits.module.TimeLimitStatus.enabled"></a>

#### enabled

false while the time limits are switched off; nothing is blocked or counted then


<a id="lauschkiste.modules.time_limits.module.TimeLimitStatus.clock_ok"></a>

#### clock\_ok

false when the system clock is not synchronized: quiet hours are not enforced then


<a id="lauschkiste.modules.time_limits.module.TimeLimitStatus.reason"></a>

#### reason

'quiet' (quiet hours) or 'limit' (the day's time is used up)


<a id="lauschkiste.modules.time_limits.module.TimeLimitStatus.until"></a>

#### until

for quiet hours, when they end ("07:00")


<a id="lauschkiste.modules.time_limits.module.clock_synchronized"></a>

#### clock\_synchronized

```python
def clock_synchronized() -> Optional[bool]
```

Whether the clock is synchronized (None if the system cannot tell).


<a id="lauschkiste.modules.time_limits.module.TimeLimits"></a>

## TimeLimits Objects

```python
class TimeLimits(CoreModule)
```

Quiet hours and a daily listening limit (off until switched on).


<a id="lauschkiste.modules.time_limits.module.TimeLimits.evaluate"></a>

#### evaluate

```python
def evaluate() -> TimeLimitStatus
```

Where the day stands (called by the tick, the status query and the actions).


<a id="lauschkiste.modules.time_limits.module.TimeLimits.status"></a>

#### status

```python
@query(path='/status')
def status() -> TimeLimitStatus
```

Quiet hours, the time used today and what is left.


<a id="lauschkiste.modules.time_limits.module.TimeLimits.allow"></a>

#### allow

```python
@action()
def allow(minutes: int = 30) -> TimeLimitStatus
```

Add listening time for today; quiet hours are lifted for that long as well. Meant for parents (put it on a card).


<a id="lauschkiste.modules.time_limits.module.TimeLimits.reset_today"></a>

#### reset\_today

```python
@action()
def reset_today() -> TimeLimitStatus
```

Count today's listening time from zero again.


<a id="lauschkiste.modules.hardware"></a>

# lauschkiste.modules.hardware

The device, its pins, and switching it off.


<a id="lauschkiste.modules.hardware.module"></a>

# lauschkiste.modules.hardware.module

The hardware core module: the active device, which pins and buses are used by whom, and power.

Device-neutral: a device plugin registers at ``hardware.devices`` and describes its pins and
interfaces; modules using pins or buses register at ``hardware.claims``. See
documentation/developers/hardware.md.


<a id="lauschkiste.modules.hardware.module.Claim"></a>

## Claim Objects

```python
class Claim(BaseModel)
```

A resource (pin or interface) a module uses; buses like I²C can be shared.


<a id="lauschkiste.modules.hardware.module.Note"></a>

## Note Objects

```python
class Note(BaseModel)
```

Something about the hardware the user may want to know: done, to do or just a fact.


<a id="lauschkiste.modules.hardware.module.Device"></a>

## Device Objects

```python
class Device(Protocol)
```

<a id="lauschkiste.modules.hardware.module.Device.describe"></a>

#### describe

```python
def describe() -> Dict[str, Any]
```

``{'name', 'model', 'pins': [{'id', 'label', 'position', 'functions'}],

'interfaces': [{'id', 'label', 'pins'}]}``


<a id="lauschkiste.modules.hardware.module.Device.pin_id"></a>

#### pin\_id

```python
def pin_id(value: Any) -> Optional[str]
```

The device's id of a pin given as the user wrote it (e.g. ``17`` or ``'GPIO17'``), None if unknown.


<a id="lauschkiste.modules.hardware.module.Device.gpio_line"></a>

#### gpio\_line

```python
def gpio_line(pin: str) -> Tuple[int, int]
```

(gpiochip number, line) of a GPIO pin.


<a id="lauschkiste.modules.hardware.module.Device.boot_pending"></a>

#### boot\_pending

```python
def boot_pending() -> List[str]
```

Settings that need the boot configuration changed (``lauschctl setup``) and a reboot.


<a id="lauschkiste.modules.hardware.module.Hardware"></a>

## Hardware Objects

```python
class Hardware(CoreModule)
```

The device Lauschkiste runs on, its pins and who uses them; shutdown and reboot.


<a id="lauschkiste.modules.hardware.module.Hardware.get_state"></a>

#### get\_state

```python
@query(path='/')
def get_state() -> HardwareState
```

The device, its pins and interfaces, who uses them, conflicts and pending boot changes.


<a id="lauschkiste.modules.hardware.module.Hardware.pin_options"></a>

#### pin\_options

```python
@query(path='/pin-options')
def pin_options() -> List[Choice]
```

GPIO pins of the device for choosing in settings, with their current users.


<a id="lauschkiste.modules.hardware.module.Hardware.gpio_line"></a>

#### gpio\_line

```python
@query(path='/gpio-line')
def gpio_line(pin: str) -> GpioLine
```

GPIO chip and line of a pin (for device plugins).


<a id="lauschkiste.modules.hardware.module.Hardware.shutdown"></a>

#### shutdown

```python
@action()
def shutdown() -> None
```

Shut the box down.


<a id="lauschkiste.modules.hardware.module.Hardware.reboot"></a>

#### reboot

```python
@action()
def reboot() -> None
```

Reboot the box.


<a id="lauschkiste.modules.rfid.readerbase"></a>

# lauschkiste.modules.rfid.readerbase

<a id="lauschkiste.modules.rfid.readerbase.ReaderBaseClass"></a>

## ReaderBaseClass Objects

```python
class ReaderBaseClass(ABC)
```

Abstract Base Class for all Reader Classes to ensure common API

How to add a reader: documentation/developers/rfid-drivers.md


<a id="lauschkiste.modules.rfid"></a>

# lauschkiste.modules.rfid

The RFID readers: noticing that a card was placed or removed.


<a id="lauschkiste.modules.rfid.module"></a>

# lauschkiste.modules.rfid.module

RFID reader framework: one thread per configured reader, card dispatch, card removal detection.

Hardware drivers register at the ``rfid.readers`` extension point. Readers are configured in the
reader config file (``rfid.reader_config``), each with the name of its driver under ``module``.


<a id="lauschkiste.modules.rfid.module.ReaderDriver"></a>

## ReaderDriver Objects

```python
class ReaderDriver(Protocol)
```

<a id="lauschkiste.modules.rfid.module.ReaderDriver.create_reader"></a>

#### create\_reader

```python
def create_reader(reader_cfg_key: str) -> Any
```

Return a reader for the reader config key: a context manager that iterates card ids

('' on timeout) and has ``stop()``.


<a id="lauschkiste.modules.rfid.module.ReaderSetting"></a>

## ReaderSetting Objects

```python
class ReaderSetting(BaseModel)
```

How a reader behaves; its driver and wiring (``module``, ``config``) are kept as they are.


<a id="lauschkiste.modules.rfid.module.CardDetected"></a>

## CardDetected Objects

```python
class CardDetected(BaseModel)
```

<a id="lauschkiste.modules.rfid.module.CardDetected.learned"></a>

#### learned

Detected while learning: its action did not run


<a id="lauschkiste.modules.rfid.module.CardRemovalTimer"></a>

## CardRemovalTimer Objects

```python
class CardRemovalTimer(threading.Thread)
```

Runs ``on_timeout`` once when the card has not been seen for about a second.


<a id="lauschkiste.modules.rfid.module.Rfid"></a>

## Rfid Objects

```python
class Rfid(CoreModule)
```

RFID readers: detect cards and run their actions.


<a id="lauschkiste.modules.rfid.module.Rfid.claims"></a>

#### claims

```python
def claims() -> List[Claim]
```

Pins and buses of the configured readers whose driver says what it uses.


<a id="lauschkiste.modules.rfid.module.Rfid.resolve_config_action"></a>

#### resolve\_config\_action

```python
def resolve_config_action(entry, where: str) -> Optional[Callable[[], Any]]
```

Turn a configured action (new or old format) into a callable, or None if invalid.


<a id="lauschkiste.modules.rfid.module.Rfid.learn"></a>

#### learn

```python
@action(path='/learn')
def learn(seconds: float = 60.0) -> None
```

Report the next card within ``seconds`` (``learned``) without running its action.


<a id="lauschkiste.modules.rfid.module.Rfid.stop_learning"></a>

#### stop\_learning

```python
@action(path='/learn/stop')
def stop_learning() -> None
```

End learning; cards run their actions again.


<a id="lauschkiste.modules.rfid.module.Rfid.list_readers"></a>

#### list\_readers

```python
@query(path='/readers')
def list_readers() -> Dict[str, str]
```

Configured readers and their driver.


<a id="lauschkiste.modules.display"></a>

# lauschkiste.modules.display

Switching the screen of the box off and on.


<a id="lauschkiste.modules.display.module"></a>

# lauschkiste.modules.display.module

The display core module: switches the backlight of the box's screen off after a time without a touch.

While the screen sleeps its touch screen is grabbed, so the touch that wakes it up never reaches the web app.
A card, a button or a key wakes it too. Screens without a controllable backlight (most HDMI monitors) are left alone.


<a id="lauschkiste.modules.display.module.Backlight"></a>

## Backlight Objects

```python
class Backlight()
```

The first backlight of the system that this process may write.


<a id="lauschkiste.modules.display.module.Evdev"></a>

## Evdev Objects

```python
class Evdev()
```

Access to the evdev library; replaced in tests.


<a id="lauschkiste.modules.display.module.Evdev.read"></a>

#### read

```python
def read(devices: List[Any], timeout: float)
```

Wait for news; returns ``([(is_touch, pressed), ...], [lost devices])``.


<a id="lauschkiste.modules.display.module.Display"></a>

## Display Objects

```python
class Display(CoreModule)
```

Switches the screen off when nobody touches it.


<a id="lauschkiste.modules.display.module.Display.get_state"></a>

#### get\_state

```python
@query(path='/state')
def get_state() -> DisplayState
```

Whether the box has a screen it can switch off, and whether the screen sleeps now.


<a id="lauschkiste.modules.display.module.Display.wake"></a>

#### wake

```python
@action()
def wake() -> None
```

Switch the screen on and start the time until it goes dark anew.


<a id="lauschkiste.modules.display.module.Display.sleep"></a>

#### sleep

```python
@action()
def sleep() -> None
```

Switch the screen off now.


<a id="lauschkiste.modules.radio"></a>

# lauschkiste.modules.radio

Internet radio stations.


<a id="lauschkiste.modules.radio.module"></a>

# lauschkiste.modules.radio.module

The radio core module: internet radio stations, one per card.

Stations are kept in ``radio.stations_file``. A station URL may point to the stream itself or to an
``.m3u``/``.pls`` playlist, which is resolved to its first stream when the station is played.


<a id="lauschkiste.modules.radio.module.Radio"></a>

## Radio Objects

```python
class Radio(CoreModule)
```

Internet radio stations.


<a id="lauschkiste.modules.radio.module.Radio.list_stations"></a>

#### list\_stations

```python
@query(path='/stations')
def list_stations() -> List[Station]
```

All stations, by name.


<a id="lauschkiste.modules.radio.module.Radio.add_station"></a>

#### add\_station

```python
@action(path='/stations', status_code=201)
def add_station(name: str, url: str, logo: Optional[str] = None) -> Station
```

Add a station; its id is derived from the name.


<a id="lauschkiste.modules.radio.module.Radio.update_station"></a>

#### update\_station

```python
@action(method='PUT', path='/stations/{station}')
def update_station(station: str,
                   name: Optional[str] = None,
                   url: Optional[str] = None,
                   logo: Optional[str] = None) -> Station
```

Change a station; fields left out stay unchanged, an empty ``logo`` removes the logo.


<a id="lauschkiste.modules.radio.module.Radio.delete_station"></a>

#### delete\_station

```python
@action(method='DELETE', path='/stations/{station}')
def delete_station(station: str) -> None
```

Delete a station. Cards playing it stop working.


<a id="lauschkiste.modules.radio.module.Radio.list_directories"></a>

#### list\_directories

```python
@query(path='/directories')
def list_directories() -> List[DirectoryInfo]
```

The places stations can be searched in (added by plugins).


<a id="lauschkiste.modules.radio.module.Radio.search"></a>

#### search

```python
@query(path='/search')
def search(term: str,
           directory: Optional[str] = None,
           limit: int = 20) -> SearchResult
```

Search the directories for stations.


<a id="lauschkiste.modules.radio.module.Radio.top"></a>

#### top

```python
@query(path='/top')
def top(directory: Optional[str] = None, limit: int = 20) -> SearchResult
```

Popular stations of the directories.


<a id="lauschkiste.modules.radio.module.Radio.import_playlist"></a>

#### import\_playlist

```python
@action(path='/import_playlist')
def import_playlist(content: str) -> ImportResult
```

Add all streams of an M3U or PLS file as stations; known addresses are skipped.


<a id="lauschkiste.modules.radio.module.Radio.export_playlist"></a>

#### export\_playlist

```python
@query(path='/export_playlist')
def export_playlist() -> Playlist
```

The stations as an M3U file.


<a id="lauschkiste.modules.radio.module.Radio.play"></a>

#### play

```python
@action()
def play(station: str) -> None
```

Play a station.


<a id="lauschkiste.modules.radio.module.Radio.forget_recent"></a>

#### forget\_recent

```python
@action()
def forget_recent(station: str) -> None
```

Take a station off the "continue" list (it stays a station).


<a id="lauschkiste.modules.radio.models"></a>

# lauschkiste.modules.radio.models

The data of the radio module: stations, search results, playlists and events.


<a id="lauschkiste.modules.radio.models.Station"></a>

## Station Objects

```python
class Station(BaseModel)
```

<a id="lauschkiste.modules.radio.models.Station.last_played"></a>

#### last\_played

when it was last played (UTC); empty for a station never played here or taken off the "continue" list


<a id="lauschkiste.modules.radio.models.StationHit"></a>

## StationHit Objects

```python
class StationHit(BaseModel)
```

A station found in a directory.


<a id="lauschkiste.modules.radio.models.StationHit.added"></a>

#### added

already one of the stations


<a id="lauschkiste.modules.radio.models.SearchResult"></a>

## SearchResult Objects

```python
class SearchResult(BaseModel)
```

<a id="lauschkiste.modules.radio.models.SearchResult.errors"></a>

#### errors

directory id -> why it gave no answer


<a id="lauschkiste.modules.radio.models.RadioDirectory"></a>

## RadioDirectory Objects

```python
class RadioDirectory(Protocol)
```

A place to find stations, registered at ``radio.directories`` by a plugin.


<a id="lauschkiste.modules.radio.models.RadioDirectory.search"></a>

#### search

```python
def search(term: str, limit: int) -> List[Dict[str, Any]]
```

Stations matching ``term`` as mappings with ``name`` and ``url``, optionally ``logo``, ``country``, ``tags``,

``codec`` and ``bitrate``.


<a id="lauschkiste.modules.radio.models.RadioDirectory.top"></a>

#### top

```python
def top(limit: int) -> List[Dict[str, Any]]
```

Popular stations, same mappings.


<a id="lauschkiste.modules.radio.playlist"></a>

# lauschkiste.modules.radio.playlist

Station lists as ``.m3u`` and ``.pls`` files, which radio apps and players import and export.


<a id="lauschkiste.modules.radio.playlist.parse_stations"></a>

#### parse\_stations

```python
def parse_stations(content: str) -> List[Dict[str, str]]
```

``[{"name", "url"}]`` of every stream in an M3U (with names from its EXTINF lines) or PLS playlist.

Raises ValueError if ``content`` has no stream or is too big.


<a id="lauschkiste.modules.radio.playlist.render_m3u"></a>

#### render\_m3u

```python
def render_m3u(stations: Iterable[Dict[str, str]]) -> str
```

An extended M3U for ``{'name', 'url'}`` pairs.


<a id="lauschkiste.modules.radio.playlist.streams_in_playlist"></a>

#### streams\_in\_playlist

```python
def streams_in_playlist(text: str) -> List[str]
```

Stream URLs of an ``.m3u`` or ``.pls`` playlist, in order.


<a id="lauschkiste.modules.player"></a>

# lauschkiste.modules.player

Playback: the player core module, its backends and the coordinator between them.


<a id="lauschkiste.modules.player.module"></a>

# lauschkiste.modules.player.module

The player core module: playback through registered backends, typed status events.


<a id="lauschkiste.modules.player.module.TRACKED_KINDS"></a>

#### TRACKED\_KINDS

Content whose module keeps its own position: restored through its action


<a id="lauschkiste.modules.player.module.Player"></a>

## Player Objects

```python
class Player(CoreModule)
```

Playback of folders, songs and albums; backends plug in at ``player.backends``.


<a id="lauschkiste.modules.player.module.Player.play"></a>

#### play

```python
@action(path='/play')
def play() -> None
```

Start or resume playback.


<a id="lauschkiste.modules.player.module.Player.pause"></a>

#### pause

```python
@action(path='/pause')
def pause(state: int = 1) -> None
```

Pause (state=1) or resume (state=0).


<a id="lauschkiste.modules.player.module.Player.toggle"></a>

#### toggle

```python
@action(path='/toggle')
def toggle() -> None
```

Toggle between play and pause.


<a id="lauschkiste.modules.player.module.Player.next"></a>

#### next

```python
@action(path='/next')
def next() -> None
```

Skip to the next song.


<a id="lauschkiste.modules.player.module.Player.prev"></a>

#### prev

```python
@action(path='/prev')
def prev() -> None
```

Go back to the previous song.


<a id="lauschkiste.modules.player.module.Player.stop_playback"></a>

#### stop\_playback

```python
@action(name='stop', path='/stop')
def stop_playback() -> None
```

Stop playback.


<a id="lauschkiste.modules.player.module.Player.seek"></a>

#### seek

```python
@action(path='/seek')
def seek(position: float) -> None
```

Jump to a position (seconds) in the current song.


<a id="lauschkiste.modules.player.module.Player.shuffle"></a>

#### shuffle

```python
@action(path='/shuffle')
def shuffle(option: str = 'toggle') -> None
```

Shuffle mode: 'toggle', 'enable' or 'disable'.


<a id="lauschkiste.modules.player.module.Player.repeat"></a>

#### repeat

```python
@action(path='/repeat')
def repeat(option: str = 'toggle') -> None
```

Repeat mode: 'toggle', 'enable', 'enable_repeat_single' or 'disable'.


<a id="lauschkiste.modules.player.module.Player.jump"></a>

#### jump

```python
@action(path='/jump')
def jump(position: int) -> None
```

Play the entry at ``position`` of the queue.


<a id="lauschkiste.modules.player.module.Player.set_speed"></a>

#### set\_speed

```python
@action(path='/speed')
def set_speed(speed: float) -> None
```

Playback speed (0.5 to 2.0) of audiobooks and podcasts; music and radio always play at 1.0.


<a id="lauschkiste.modules.player.module.Player.get_queue"></a>

#### get\_queue

```python
@query(path='/queue')
def get_queue() -> List[QueueEntry]
```

The queue with title and duration from the library.


<a id="lauschkiste.modules.player.module.Player.stop_after_current"></a>

#### stop\_after\_current

```python
@action(path='/stop-after-current')
def stop_after_current(enabled: bool = True) -> None
```

Stop once the current song, chapter or episode has played to its end (sleep timer).


<a id="lauschkiste.modules.player.module.Player.rewind"></a>

#### rewind

```python
@action(path='/rewind')
def rewind() -> None
```

Restart the playlist from its first song.


<a id="lauschkiste.modules.player.module.Player.resume"></a>

#### resume

```python
@action(path='/resume')
def resume() -> None
```

Resume the last played folder where it stopped.


<a id="lauschkiste.modules.player.module.Player.play_folder"></a>

#### play\_folder

```python
@action(path='/folder')
def play_folder(folder: str, recursive: bool = False) -> None
```

Play a folder of the music library.


<a id="lauschkiste.modules.player.module.Player.play_card"></a>

#### play\_card

```python
@action()
def play_card(folder: str, recursive: bool = False) -> None
```

Play a folder; a second swipe of the same card runs the second-swipe action.


<a id="lauschkiste.modules.player.module.Player.play_single"></a>

#### play\_single

```python
@action(path='/song')
def play_single(song_url: str, provider: Optional[str] = None) -> None
```

Play a single song of the library or of a backend's own catalog (``provider``).


<a id="lauschkiste.modules.player.module.Player.play_album"></a>

#### play\_album

```python
@action(path='/album')
def play_album(albumartist: str,
               album: str,
               content_uri: Optional[str] = None,
               provider: Optional[str] = None) -> None
```

Play an album of the library or of a backend's own catalog (``provider``).


<a id="lauschkiste.modules.player.module.Player.play_files"></a>

#### play\_files

```python
@action(path='/files')
def play_files(files: List[str],
               start: int = 0,
               position: float = 0.0,
               ordered: bool = False,
               context: Optional[PlaybackContext] = None) -> None
```

Play files of the library (or URLs), from ``position`` seconds into the file at index ``start``;

``ordered`` plays them in order, ignoring shuffle and repeat. ``context`` says what is played
(shown by the web app; without it, music).


<a id="lauschkiste.modules.player.module.Player.playerstatus"></a>

#### playerstatus

```python
@query(path='/status')
def playerstatus() -> PlayerStatus
```

Current player status.


<a id="lauschkiste.modules.player.module.Player.get_volume"></a>

#### get\_volume

```python
@query(path='/volume')
def get_volume() -> VolumeLevel
```

Current playback volume of the active backend.


<a id="lauschkiste.modules.player.module.Player.set_volume"></a>

#### set\_volume

```python
@action(method='PUT', path='/volume')
def set_volume(volume: int) -> VolumeLevel
```

Set the playback volume of the active backend.


<a id="lauschkiste.modules.player.module.Player.list_backends"></a>

#### list\_backends

```python
@query(path='/backends')
def list_backends() -> List[str]
```

Registered backends.


<a id="lauschkiste.modules.player.module.Player.get_active_backend"></a>

#### get\_active\_backend

```python
@query(path='/backends/active')
def get_active_backend() -> BackendName
```

The backend playing right now.


<a id="lauschkiste.modules.player.module.Player.get_default_backend"></a>

#### get\_default\_backend

```python
@query(path='/backends/default')
def get_default_backend() -> BackendName
```

The backend used for content without an explicit provider.


<a id="lauschkiste.modules.player.module.Player.select_backend"></a>

#### select\_backend

```python
@action(method='PUT', path='/backends/active')
def select_backend(name: str, pause: bool = False) -> BackendName
```

Switch to another backend; the current one stops, or with ``pause`` can go on later where it was.


<a id="lauschkiste.modules.player.audio_output"></a>

# lauschkiste.modules.player.audio\_output

PCM output through sounddevice/PortAudio, shared by the local_audio backend and the jingle.


<a id="lauschkiste.modules.player.audio_output.volume_gain"></a>

#### volume\_gain

```python
def volume_gain(volume: int) -> float
```

Gain of a 0-100 volume setting. Cubic like PulseAudio's, so equal steps of the slider sound about

equally loud: 50 % is -18 dB, not -6 dB as a linear gain would be.


<a id="lauschkiste.modules.player.audio_output.scale_gain"></a>

#### scale\_gain

```python
def scale_gain(data: bytes, gain: float) -> bytes
```

Scale packed s16 PCM by ``gain``. No-op at full gain (the common case).


<a id="lauschkiste.modules.player.audio_output.scale_volume"></a>

#### scale\_volume

```python
def scale_volume(data: bytes, volume: int) -> bytes
```

Scale packed s16 PCM linearly by volume (0-100), e.g. a sound relative to the current output volume.


<a id="lauschkiste.modules.player.audio_output.AudioSink"></a>

## AudioSink Objects

```python
class AudioSink()
```

What a decoded track is written to. Exists so tests don't need a real audio device.


<a id="lauschkiste.modules.player.audio_output.AudioSink.close"></a>

#### close

```python
def close(discard: bool = False) -> float
```

Stop the output; ``discard`` drops what is still buffered. Returns the dropped seconds.


<a id="lauschkiste.modules.player.audio_output.PortAudioSink"></a>

## PortAudioSink Objects

```python
class PortAudioSink(AudioSink)
```

Real output via sounddevice/PortAudio. Falls back to silent (no-op) if no device is

available -- e.g. the no-audio docker dev stack, or a CI box -- rather than raising and
killing the daemon.

The stream starts once ``PREFILL_SECONDS`` of audio are decoded, so the slow start of a track
(opening and probing the file) doesn't empty the device buffer right away.


<a id="lauschkiste.modules.player.audio_output.PortAudioSink.LATENCY"></a>

#### LATENCY

A larger device buffer means fewer wake-ups: on a Pi Zero 0.3 s needs half the CPU of the default 35 ms


<a id="lauschkiste.modules.player.audio_output.PortAudioSink.CHUNK_SECONDS"></a>

#### CHUNK\_SECONDS

Writes are collected to this length: fewer calls through PortAudio and ALSA


<a id="lauschkiste.modules.player.audio_output.PortAudioSink.LEAD_IN_SECONDS"></a>

#### LEAD\_IN\_SECONDS

Amplifiers like the MAX98357A thump when the clock starts or stops with the signal. So the stream

starts with silence, the first audio fades in, and it ends with silence.


<a id="lauschkiste.modules.player.audio_output.play_file"></a>

#### play\_file

```python
def play_file(path: str,
              volume: int = 100,
              sink=None,
              should_stop=lambda: False) -> None
```

Decode ``path`` and play it to the end (or until ``should_stop()``), blocking.


<a id="lauschkiste.modules.player.status"></a>

# lauschkiste.modules.player.status

Typed player status, independent of the backend that produced it.


<a id="lauschkiste.modules.player.status.PlaybackContext"></a>

## PlaybackContext Objects

```python
class PlaybackContext(BaseModel)
```

What is playing: its content type, a title, and the card action that plays it.


<a id="lauschkiste.modules.player.status.PlaybackContext.image"></a>

#### image

A picture of what plays (a station's logo, a podcast's artwork); shown when the file has no cover of its own


<a id="lauschkiste.modules.player.status.PlaybackContext.cover"></a>

#### cover

A picture shown instead of the files' own covers (a cover chosen for an audiobook)


<a id="lauschkiste.modules.player.status.PlaybackContext.titles"></a>

#### titles

Titles of single files (library paths), shown instead of their tags (renamed audiobook chapters)


<a id="lauschkiste.modules.player.status.PlayerStatus"></a>

## PlayerStatus Objects

```python
class PlayerStatus(BaseModel)
```

<a id="lauschkiste.modules.player.status.PlayerStatus.name"></a>

#### name

Name of a stream (radio station)


<a id="lauschkiste.modules.player.status.PlayerStatus.genre"></a>

#### genre

What the stream says about itself (radio): its genre and a short description


<a id="lauschkiste.modules.player.status.PlayerStatus.ended"></a>

#### ended

Stopped because the queue played to its end, not by a stop or the sleep timer


<a id="lauschkiste.modules.player.status.status_from_backend"></a>

#### status\_from\_backend

```python
def status_from_backend(raw: Mapping[str, Any], provider: str) -> PlayerStatus
```

Build a :class:`PlayerStatus` from a backend's raw status mapping.


<a id="lauschkiste.modules.player.coordinator"></a>

# lauschkiste.modules.player.coordinator

<a id="lauschkiste.modules.player.coordinator.PlayerCoordinator"></a>

## PlayerCoordinator Objects

```python
class PlayerCoordinator()
```

Provider-neutral facade for playback and content backends.


<a id="lauschkiste.modules.player.coordinator.PlayerCoordinator.__init__"></a>

#### \_\_init\_\_

```python
def __init__(second_swipe_action: Optional[Callable[[], Any]] = None)
```

**Arguments**:

- `second_swipe_action`: runs on a second swipe of the same card instead of the
backend's own second-swipe behavior

<a id="lauschkiste.modules.player.coordinator.PlayerCoordinator.register_backend"></a>

#### register\_backend

```python
def register_backend(name: str,
                     backend: Any,
                     make_active: bool = False) -> None
```

Register a backend, selecting the first registered backend by default.


<a id="lauschkiste.modules.player.coordinator.PlayerCoordinator.set_default_backend"></a>

#### set\_default\_backend

```python
def set_default_backend(name: str) -> None
```

Make ``name`` the backend used for content without an explicit provider.


<a id="lauschkiste.modules.player.coordinator.PlayerCoordinator.select_backend"></a>

#### select\_backend

```python
def select_backend(name: str, stop: bool = True)
```

Select another registered backend; the current one is stopped, or left as it is.


<a id="lauschkiste.modules.player.coordinator.PlayerCoordinator.set_speed"></a>

#### set\_speed

```python
def set_speed(speed)
```

Optional for backends; NotImplementedError if the active one can't change the speed.


<a id="lauschkiste.modules.player.coordinator.PlayerCoordinator.play_files"></a>

#### play\_files

```python
def play_files(paths, start=0, position=0.0, ordered=False)
```

Play a list of songs (paths below the library, absolute or relative).


<a id="lauschkiste.modules.player.coordinator.PlayerCoordinator.load_files"></a>

#### load\_files

```python
def load_files(paths, start=0, position=0.0, ordered=False)
```

Queue songs paused at ``position``; NotImplementedError if the backend can't.


<a id="lauschkiste.modules.player.backends"></a>

# lauschkiste.modules.player.backends

Playback backend implementations used by the player coordinator.


<a id="lauschkiste.modules.player.backends.local_audio"></a>

# lauschkiste.modules.player.backends.local\_audio

Default player backend: decodes audio directly (PyAV) and writes PCM to the machine's normal audio output

(sounddevice/PortAudio), without an external player process.

Playback runs on one dedicated worker thread. Every control method (play/pause/stop/next/prev/
seek/play_folder/...) updates `_state`/`_index`/`_position` under `_cv` and sets `_abort` to
interrupt whatever the worker is currently doing; the worker reopens/seeks the current track
whenever it's told to (re)start one. This keeps the state machine in one place instead of trying
to signal a live decode loop with finer-grained commands.


<a id="lauschkiste.modules.player.backends.local_audio.ca_file"></a>

#### ca\_file

```python
def ca_file()
```

The CA bundle for https streams: the ffmpeg of the av wheels does not know the system's.


<a id="lauschkiste.modules.player.backends.local_audio.PlayerLocalAudio"></a>

## PlayerLocalAudio Objects

```python
class PlayerLocalAudio()
```

Decode-and-output player backend. See module docstring for the state machine.


<a id="lauschkiste.modules.player.backends.local_audio.PlayerLocalAudio.set_level_callback"></a>

#### set\_level\_callback

```python
def set_level_callback(callback)
```

``callback(left, right, delay)`` for the level of the output, or None.


<a id="lauschkiste.modules.player.backends.local_audio.PlayerLocalAudio.rewind"></a>

#### rewind

```python
def rewind()
```

Re-start current playlist from the first track.


<a id="lauschkiste.modules.player.backends.local_audio.PlayerLocalAudio.load_files"></a>

#### load\_files

```python
def load_files(paths, start=0, position=0.0, ordered=False)
```

Like ``play_files``, but paused there; ``play`` continues.


<a id="lauschkiste.modules.player.backends.prefetch"></a>

# lauschkiste.modules.player.backends.prefetch

Reads decoded audio of a network stream ahead on its own thread.

A stalled network read blocks only the reading thread; the player keeps playing what is buffered. The reading thread
owns the stream: it closes it when it is done, so stopping never waits for a stalled read.


<a id="lauschkiste.modules.player.backends.prefetch.Prefetch"></a>

## Prefetch Objects

```python
class Prefetch()
```

Iterates over ``source`` (frames with ``samples`` and ``sample_rate``) buffered up to ``seconds`` of audio.


<a id="lauschkiste.modules.player.backends.prefetch.Prefetch.wait_ready"></a>

#### wait\_ready

```python
def wait_ready(seconds: float, timeout: float,
               interrupted: Callable[[], bool]) -> None
```

Wait until ``seconds`` of audio are buffered, the stream ended, ``timeout`` ran out or ``interrupted()``.


<a id="lauschkiste.modules.player.backend"></a>

# lauschkiste.modules.player.backend

Protocol a player backend implements to register at the ``player.backends`` extension point.

Optional capabilities (library browsing, cover art, rewind, ...) are looked up by name at call
time; a backend without them makes the corresponding operation answer 501. One of them is
``load_files(paths, start, position, ordered)``: like ``play_files``, but paused there; with it the player loads
what played before a restart.


<a id="lauschkiste.modules.player.backend.PlayerBackend"></a>

## PlayerBackend Objects

```python
class PlayerBackend(Protocol)
```

<a id="lauschkiste.modules.player.backend.PlayerBackend.set_status_callback"></a>

#### set\_status\_callback

```python
def set_status_callback(callback: Callable[[Mapping[str, Any]], None]) -> None
```

Receive the raw status mapping whenever it changes (only forwarded while active).


<a id="lauschkiste.modules.player.backend.PlayerBackend.jump"></a>

#### jump

```python
def jump(position: int) -> None
```

Play the queue entry at ``position``.


<a id="lauschkiste.modules.player.backend.PlayerBackend.stop_after_current"></a>

#### stop\_after\_current

```python
def stop_after_current(enabled: bool = True) -> None
```

Stop once the current entry has played to its end.


<a id="lauschkiste.modules.player.backend.PlayerBackend.play_files"></a>

#### play\_files

```python
def play_files(paths: List[str],
               start: int = 0,
               position: float = 0.0,
               ordered: bool = False) -> None
```

Replace the queue with ``paths`` (absolute or relative to the library) and play from

``position`` seconds into the entry at index ``start``. ``ordered`` plays the queue in order,
ignoring shuffle and repeat until other content is played.


<a id="lauschkiste.modules.player.backend.LevelMeter"></a>

## LevelMeter Objects

```python
class LevelMeter(Protocol)
```

<a id="lauschkiste.modules.player.backend.LevelMeter.level"></a>

#### level

```python
def level(left: float, right: float, delay: float) -> None
```

RMS level (0..1) of each channel of the output, audible in ``delay`` seconds; about ten times a second

while playing (only with backends that can measure it, e.g. local_audio).


<a id="lauschkiste.modules.player.backend.Resolver"></a>

## Resolver Objects

```python
class Resolver(Protocol)
```

<a id="lauschkiste.modules.player.backend.Resolver.resolve"></a>

#### resolve

```python
def resolve(url: str) -> Tuple[str, Dict[str, str]]
```

The URL to open and the HTTP headers to send for a track URL with the scheme this resolver is

registered for (``player.resolvers``), so that credentials never appear in queues, status or logs.


<a id="lauschkiste.modules.kiosk"></a>

# lauschkiste.modules.kiosk

The children's view on the screen of the box.


<a id="lauschkiste.modules.kiosk.app"></a>

# lauschkiste.modules.kiosk.app

What a plugin implements to bring its own kiosk app.


<a id="lauschkiste.modules.kiosk.app.KioskApp"></a>

## KioskApp Objects

```python
class KioskApp(Protocol)
```

A frontend for the screen on the box, registered at ``kiosk.apps``.


<a id="lauschkiste.modules.kiosk.app.KioskApp.directory"></a>

#### directory

```python
def directory() -> Path
```

The folder with the app's built web files.


<a id="lauschkiste.modules.kiosk.module"></a>

# lauschkiste.modules.kiosk.module

The kiosk core module: what the screen on the box shows.

The browser on the box always opens ``/kiosk/``. When the kiosk is on, that serves the chosen kiosk app, a reduced
view a child can use; otherwise it forwards to the normal web app. Kiosk apps are modules that register at
``kiosk.apps`` (the key is the module's name, which is also where the app's settings live)::

    class MyKioskApp:
        title = 'My kiosk'               # shown in the choice, optional
        entry = 'index.html'             # the page served at /kiosk/, optional

        def directory(self) -> Path:     # the folder with the built web files
            ...

Files are served below ``/kiosk/`` relative to that folder, so a build with relative paths works as it is.
An app learns about changes of the kiosk from the event ``kiosk.state``.


<a id="lauschkiste.modules.kiosk.module.HASHED_ASSETS_DIR"></a>

#### HASHED\_ASSETS\_DIR

Build tools put content-hashed files here; a new build gives them new names.


<a id="lauschkiste.modules.kiosk.module.Kiosk"></a>

## Kiosk Objects

```python
class Kiosk(CoreModule)
```

The reduced view for the screen on the box.


<a id="lauschkiste.modules.kiosk.module.Kiosk.get_state"></a>

#### get\_state

```python
@query(path='/state')
def get_state() -> KioskState
```

Whether the kiosk is on, which app the screen shows and which apps are installed.


<a id="lauschkiste.modules.kiosk.module.Kiosk.list_apps"></a>

#### list\_apps

```python
@query(path='/apps')
def list_apps() -> List[Choice]
```

The installed kiosk apps.


<a id="lauschkiste.modules.kiosk.standard"></a>

# lauschkiste.modules.kiosk.standard

The kiosk app that ships with Lauschkiste: the player and the library as big tiles, without settings.

Its themes are CSS files of variables (see ``resources/kiosk-themes/``). More of them can be put in
``kiosk-themes/`` in the data directory; a file there replaces a built-in theme of the same name.


<a id="lauschkiste.modules.kiosk.standard.KioskStandard"></a>

## KioskStandard Objects

```python
class KioskStandard(CoreModule)
```

The standard kiosk app.


<a id="lauschkiste.modules.kiosk.standard.KioskStandard.list_themes"></a>

#### list\_themes

```python
@query(path='/themes')
def list_themes() -> List[Choice]
```

The themes to choose from.


<a id="lauschkiste.modules.input"></a>

# lauschkiste.modules.input

Keys of USB buttons, keyboards and headsets.


<a id="lauschkiste.modules.input.module"></a>

# lauschkiste.modules.input.module

The input core module: keys of evdev input devices (USB buttons, keyboards, headset buttons) run actions.

Configured under ``input:``::

    input:
      media_keys: false          # play/pause/next/volume keys of any device (e.g. a Bluetooth headset)
      devices:
        joystick:
          device_name: DragonRise Inc.   Generic   USB
          exact: false           # substring match of the device name
          keys:
            BTN_TRIGGER: {action: player.toggle}
            297: {action: player.prev}


<a id="lauschkiste.modules.input.module.Evdev"></a>

## Evdev Objects

```python
class Evdev()
```

Access to the evdev library; replaced in tests.


<a id="lauschkiste.modules.input.module.Evdev.key_downs"></a>

#### key\_downs

```python
def key_downs(device, stop: threading.Event)
```

Yield key codes pressed on ``device`` until ``stop`` is set; raises OSError on disconnect.


<a id="lauschkiste.modules.input.module.InputDevices"></a>

## InputDevices Objects

```python
class InputDevices(CoreModule)
```

Keys of input devices run actions.


<a id="lauschkiste.modules.input.module.InputDevices.available_devices"></a>

#### available\_devices

```python
@query(path='/available')
def available_devices() -> List[Choice]
```

Names of the input devices connected right now, for configuring keys.


<a id="lauschkiste.modules.input.module.InputDevices.list_devices"></a>

#### list\_devices

```python
@query(path='/devices')
def list_devices() -> List[DeviceState]
```

Configured input devices and whether they are connected.


<a id="lauschkiste.modules.volume"></a>

# lauschkiste.modules.volume

Volume, mute and audio outputs.


<a id="lauschkiste.modules.volume.module"></a>

# lauschkiste.modules.volume.module

The volume core module: volume, mute, soft maximum, output selection and fade-out.

The mixer is PulseAudio/PipeWire (via pulsectl) when a server is reachable, otherwise the volume of
the active player backend.


<a id="lauschkiste.modules.volume.module.PlayerMixer"></a>

## PlayerMixer Objects

```python
class PlayerMixer()
```

Volume of the active player backend; no outputs to choose from.


<a id="lauschkiste.modules.volume.module.PulseMixer"></a>

## PulseMixer Objects

```python
class PulseMixer()
```

PulseAudio/PipeWire default sink; ``volume_limit`` of an output scales 0..100 to 0..limit.


<a id="lauschkiste.modules.volume.module.pulse_sinks"></a>

#### pulse\_sinks

```python
def pulse_sinks() -> List[Choice]
```

Sinks of the PulseAudio/PipeWire server; empty if there is none.


<a id="lauschkiste.modules.volume.module.Volume"></a>

## Volume Objects

```python
class Volume(CoreModule)
```

Volume, mute, soft maximum and audio output.


<a id="lauschkiste.modules.volume.module.Volume.get_volume"></a>

#### get\_volume

```python
@query(path='')
def get_volume() -> VolumeState
```

Current volume, mute state and soft maximum.


<a id="lauschkiste.modules.volume.module.Volume.set_volume"></a>

#### set\_volume

```python
@action(method='PUT', path='')
def set_volume(volume: int) -> VolumeState
```

Set the volume (0-100, limited to the soft maximum).


<a id="lauschkiste.modules.volume.module.Volume.change_volume"></a>

#### change\_volume

```python
@action(path='/change')
def change_volume(step: int = 5) -> VolumeState
```

Change the volume by ``step`` (negative to lower it).


<a id="lauschkiste.modules.volume.module.Volume.mute"></a>

#### mute

```python
@action(path='/mute')
def mute(mute: Optional[bool] = None) -> VolumeState
```

Mute or unmute; toggles when ``mute`` is left out.


<a id="lauschkiste.modules.volume.module.Volume.list_sinks"></a>

#### list\_sinks

```python
@query(path='/sinks')
def list_sinks() -> List[Choice]
```

Audio devices of the PulseAudio/PipeWire server, for choosing outputs.


<a id="lauschkiste.modules.volume.module.Volume.set_soft_max_volume"></a>

#### set\_soft\_max\_volume

```python
@action(method='PUT', path='/soft-max')
def set_soft_max_volume(max_volume: int) -> VolumeState
```

Limit the volume that can be set (0-100); lowers the current volume if needed.


<a id="lauschkiste.modules.volume.module.Volume.get_outputs"></a>

#### get\_outputs

```python
@query(path='/outputs')
def get_outputs() -> OutputsState
```

Configured outputs that are available right now.


<a id="lauschkiste.modules.volume.module.Volume.set_output"></a>

#### set\_output

```python
@action(method='PUT', path='/outputs/active')
def set_output(name: str) -> OutputsState
```

Switch the audio output.


<a id="lauschkiste.modules.volume.module.Volume.toggle_output"></a>

#### toggle\_output

```python
@action(path='/outputs/toggle')
def toggle_output() -> OutputsState
```

Switch to the next available output.


<a id="lauschkiste.modules.volume.module.Volume.fade_out"></a>

#### fade\_out

```python
@action(path='/fade-out')
def fade_out(seconds: float = 10.0) -> None
```

Lower the volume to zero over ``seconds``, stop playback, then restore the volume.


<a id="lauschkiste.modules.podcasts"></a>

# lauschkiste.modules.podcasts

Podcasts: feeds and their episodes.


<a id="lauschkiste.modules.podcasts.feed"></a>

# lauschkiste.modules.podcasts.feed

Reading podcast feeds (RSS with the iTunes extensions).


<a id="lauschkiste.modules.podcasts.feed.parse_feed"></a>

#### parse\_feed

```python
def parse_feed(content: bytes) -> Dict[str, Any]
```

``{'title', 'image', 'episodes': [{'id', 'title', 'url', 'published', 'duration', 'image'}]}``,

newest episode first. Raises FeedError if ``content`` is not an RSS or Atom feed with audio.


<a id="lauschkiste.modules.podcasts.feed.finish_feed"></a>

#### finish\_feed

```python
def finish_feed(feed: Dict[str, Any]) -> Dict[str, Any]
```

Turn each episode's ``guid`` into its ``id`` and sort the episodes newest first.


<a id="lauschkiste.modules.podcasts.module"></a>

# lauschkiste.modules.podcasts.module

The podcasts core module: podcast feeds, episodes streamed and continued where they stopped.

Subscribed podcasts are kept in ``podcasts.podcasts_file``, the episodes of each feed are cached in
``podcasts.cache_dir`` and fetched again when older than ``refresh_minutes``. The position is kept
per episode; an episode played to the end counts as heard.


<a id="lauschkiste.modules.podcasts.module.EpisodeProvider"></a>

## EpisodeProvider Objects

```python
class EpisodeProvider()
```

``cache.providers`` entry ``podcasts``: an episode is the file of its feed entry.


<a id="lauschkiste.modules.podcasts.module.Podcasts"></a>

## Podcasts Objects

```python
class Podcasts(CoreModule)
```

Podcasts: subscribe to feeds, play episodes and continue them.


<a id="lauschkiste.modules.podcasts.module.Podcasts.list_podcasts"></a>

#### list\_podcasts

```python
@query(path='/')
def list_podcasts() -> List[Podcast]
```

All podcasts, by name, with the number of (unheard) episodes.


<a id="lauschkiste.modules.podcasts.module.Podcasts.list_episodes"></a>

#### list\_episodes

```python
@query(path='/{podcast}/episodes')
def list_episodes(podcast: str) -> List[Episode]
```

Episodes of a podcast, newest first (the feed is fetched again when stale).


<a id="lauschkiste.modules.podcasts.module.Podcasts.add_podcast"></a>

#### add\_podcast

```python
@action(path='/', status_code=201)
def add_podcast(url: str, name: Optional[str] = None) -> Podcast
```

Subscribe to a feed; the name defaults to the feed's title.


<a id="lauschkiste.modules.podcasts.module.Podcasts.update_podcast"></a>

#### update\_podcast

```python
@action(method='PUT', path='/{podcast}')
def update_podcast(podcast: str, name: str) -> Podcast
```

Rename a podcast.


<a id="lauschkiste.modules.podcasts.module.Podcasts.delete_podcast"></a>

#### delete\_podcast

```python
@action(method='DELETE', path='/{podcast}')
def delete_podcast(podcast: str) -> None
```

Unsubscribe from a podcast. Cards playing it stop working.


<a id="lauschkiste.modules.podcasts.module.Podcasts.refresh"></a>

#### refresh

```python
@action(path='/refresh')
def refresh(podcast: Optional[str] = None) -> None
```

Fetch the episodes of one podcast, or of all.


<a id="lauschkiste.modules.podcasts.module.Podcasts.list_directories"></a>

#### list\_directories

```python
@query(path='/directories')
def list_directories() -> List[DirectoryInfo]
```

The places podcasts can be searched in (added by plugins).


<a id="lauschkiste.modules.podcasts.module.Podcasts.search"></a>

#### search

```python
@query(path='/search')
def search(term: str,
           directory: Optional[str] = None,
           limit: int = 20) -> SearchResult
```

Search the directories for podcasts.


<a id="lauschkiste.modules.podcasts.module.Podcasts.top"></a>

#### top

```python
@query(path='/top')
def top(directory: Optional[str] = None, limit: int = 20) -> SearchResult
```

Popular podcasts of the directories.


<a id="lauschkiste.modules.podcasts.module.Podcasts.import_opml"></a>

#### import\_opml

```python
@action(path='/import_opml')
def import_opml(content: str) -> ImportResult
```

Subscribe to all feeds of an OPML file (for example exported by AntennaPod). The episodes

are fetched in the background.


<a id="lauschkiste.modules.podcasts.module.Podcasts.export_opml"></a>

#### export\_opml

```python
@query(path='/export_opml')
def export_opml() -> Opml
```

The subscriptions as an OPML file.


<a id="lauschkiste.modules.podcasts.module.Podcasts.hide_from_continue"></a>

#### hide\_from\_continue

```python
@action()
def hide_from_continue(podcast: str) -> None
```

Take a podcast off the "continue" list until a new episode comes or one is heard.


<a id="lauschkiste.modules.podcasts.module.Podcasts.play"></a>

#### play

```python
@action()
def play(podcast: str,
         episode: Optional[str] = None,
         after_episode: Optional[AfterEpisode] = None) -> None
```

Play an episode where it stopped; without ``episode`` the newest unheard one (or the

newest, when all are heard). ``after_episode`` also sets what plays afterwards; with 'newer' the
oldest unheard episode comes first, so that the podcast plays in order.


<a id="lauschkiste.modules.podcasts.module.Podcasts.set_after_episode"></a>

#### set\_after\_episode

```python
@action()
def set_after_episode(podcast: str, after_episode: AfterEpisode) -> None
```

Set what plays when an episode of the podcast has ended: nothing, or the next newer or older unheard one.


<a id="lauschkiste.modules.podcasts.module.Podcasts.set_heard"></a>

#### set\_heard

```python
@action()
def set_heard(podcast: str, episode: str, heard: bool = True) -> None
```

Mark an episode as heard (or not); either way it starts from the beginning next time.


<a id="lauschkiste.modules.podcasts.models"></a>

# lauschkiste.modules.podcasts.models

The data of the podcasts module: settings, podcasts, episodes, search results and events.


<a id="lauschkiste.modules.podcasts.models.AfterEpisode"></a>

#### AfterEpisode

What plays when an episode has ended: nothing, or the next unheard episode in this direction


<a id="lauschkiste.modules.podcasts.models.Podcast"></a>

## Podcast Objects

```python
class Podcast(BaseModel)
```

<a id="lauschkiste.modules.podcasts.models.Podcast.hidden"></a>

#### hidden

taken off the "continue" list; it comes back with a new episode or when one is heard


<a id="lauschkiste.modules.podcasts.models.Episode"></a>

## Episode Objects

```python
class Episode(BaseModel)
```

<a id="lauschkiste.modules.podcasts.models.Episode.item"></a>

#### item

the item id at ``cache`` (the episode can be downloaded)


<a id="lauschkiste.modules.podcasts.models.Episode.availability"></a>

#### availability

'stream' (played over the network) or 'cached' (downloaded to the box)


<a id="lauschkiste.modules.podcasts.models.Episode.downloadable"></a>

#### downloadable

False when the publisher allows streaming only


<a id="lauschkiste.modules.podcasts.models.PodcastHit"></a>

## PodcastHit Objects

```python
class PodcastHit(BaseModel)
```

A podcast found in a directory.


<a id="lauschkiste.modules.podcasts.models.SearchResult"></a>

## SearchResult Objects

```python
class SearchResult(BaseModel)
```

<a id="lauschkiste.modules.podcasts.models.SearchResult.errors"></a>

#### errors

directory id -> why it gave no answer


<a id="lauschkiste.modules.podcasts.models.PodcastDirectory"></a>

## PodcastDirectory Objects

```python
class PodcastDirectory(Protocol)
```

A place to find podcasts, registered at ``podcasts.directories`` by a plugin.


<a id="lauschkiste.modules.podcasts.models.PodcastDirectory.search"></a>

#### search

```python
def search(term: str, limit: int) -> List[Dict[str, Any]]
```

Podcasts matching ``term`` as mappings with ``title``, ``feed_url`` and optionally ``author``, ``image``.


<a id="lauschkiste.modules.podcasts.models.PodcastDirectory.top"></a>

#### top

```python
def top(limit: int) -> List[Dict[str, Any]]
```

Popular podcasts, same mappings.


<a id="lauschkiste.modules.podcasts.models.PodcastFeedSource"></a>

## PodcastFeedSource Objects

```python
class PodcastFeedSource(Protocol)
```

Episodes of pages that are no RSS or Atom feed, registered at ``podcasts.feeds`` by a plugin.


<a id="lauschkiste.modules.podcasts.models.PodcastFeedSource.handles"></a>

#### handles

```python
def handles(url: str) -> bool
```

Whether ``url`` is one of this source's pages.


<a id="lauschkiste.modules.podcasts.models.PodcastFeedSource.fetch"></a>

#### fetch

```python
def fetch(url: str) -> Dict[str, Any]
```

``{'title', 'image', 'episodes': [{'guid', 'title', 'url', 'published', 'duration', 'image',

'downloadable'}]}``; ``published`` is an ISO 8601 time, ``downloadable`` may be left out (True).
Raises ``FeedError`` when the page cannot be read.


<a id="lauschkiste.modules.podcasts.opml"></a>

# lauschkiste.modules.podcasts.opml

OPML, the list format podcast apps (AntennaPod and others) import and export their subscriptions with.


<a id="lauschkiste.modules.podcasts.opml.normalize_url"></a>

#### normalize\_url

```python
def normalize_url(url: str) -> str
```

A feed address for comparing: scheme and host in lower case, no fragment, no trailing slash.


<a id="lauschkiste.modules.podcasts.opml.parse_opml"></a>

#### parse\_opml

```python
def parse_opml(content: str) -> List[Dict[str, str]]
```

``[{'title', 'url'}]`` of every feed in an OPML document (outlines may be nested in folders).

Raises ValueError if ``content`` is not OPML.


<a id="lauschkiste.modules.podcasts.opml.render_opml"></a>

#### render\_opml

```python
def render_opml(podcasts: Iterable[Tuple[str, str]],
                title: str = 'Lauschkiste') -> str
```

OPML 2.0 for ``(name, feed address)`` pairs.


