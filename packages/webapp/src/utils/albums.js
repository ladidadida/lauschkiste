const flatByAlbum = (albumList, entry) => {
  const { album } = entry;
  const list = Array.isArray(album)
    ? album.map(name => ({ ...entry, album: name }))
    : [entry];

  return [...albumList, ...list];
};

// Cover URLs are absolute (http(s) or a path of this server) or names in the web app's cover cache.
const coverSrc = (coverUrl) => (
  coverUrl.startsWith('http') || coverUrl.startsWith('/') ? coverUrl : `/cover-cache/${coverUrl}`
);

export { coverSrc, flatByAlbum };
