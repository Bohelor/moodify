"""spotifyclient: the one spot in the app that talks to spotify.

the rest of the app just calls ``client.search_artists("queen")`` and doesn't care how it works. 
inside, the client either hits the real spotify web api (when keys are set) or pulls from
our offline sample catalogue. either way you get back the
same shaped dicts, so nothing else has to change.
"""

from django.conf import settings

from . import sample_catalog


class SpotifyClient:
    """search spotify for artists, albums and tracks."""

    def __init__(self, client_id=None, client_secret=None):
        # fall back to the keys from settings/.env if none were passed in
        self.client_id = client_id or settings.SPOTIFY_CLIENT_ID
        self.client_secret = client_secret or settings.SPOTIFY_CLIENT_SECRET
        self.access_token = None
        self._spotify = None  # the spotipy object, only built when we need it

    @property
    def is_live(self):
        # true when we have real spotify keys, false = offline mode
        return bool(self.client_id and self.client_secret)

    def authenticate(self):
        """log in to spotify and remember the connection.

        only runs in live mode. we import spotipy in here (not at the top) so
        the app still boots even if something's off with the library.
        """
        if not self.is_live:
            return None
        import spotipy
        from spotipy.oauth2 import SpotifyClientCredentials

        auth = SpotifyClientCredentials(
            client_id=self.client_id, client_secret=self.client_secret
        )
        self._spotify = spotipy.Spotify(auth_manager=auth)
        self.access_token = auth.get_access_token(as_dict=False)
        return self._spotify

    def refresh_token(self):
        # grab a fresh connection (tokens expire after ~an hour)
        self._spotify = None
        self.access_token = None
        return self.authenticate()

    def _client(self):
        # hand back a ready spotipy client, logging in the first time
        if self._spotify is None:
            self.authenticate()
        return self._spotify

    def _safe_live(self, call, default):
        """run a live spotify call, returning ``default`` if it blows up.

        spotify can throw errors (bad request, rate limit, network hiccup). we
        swallow it here so one failed call never takes down a whole page — we
        just fall back to whatever's already saved.
        """
        try:
            return call()
        except Exception as error:  # noqa: BLE001 - any api/network error
            print(f"[SpotifyClient] live call failed, using fallback: {error}")
            return default

    def search_artists(self, query, limit=10):
        # list of artist dicts matching the query
        if self.is_live:
            result = self._safe_live(
                lambda: self._client().search(q=query, type="artist", limit=limit), {}
            )
            return result.get("artists", {}).get("items", [])
        return self._offline_search(query, limit, kind="artist")

    def search_tracks(self, query, limit=10):
        if self.is_live:
            result = self._safe_live(
                lambda: self._client().search(q=query, type="track", limit=limit), {}
            )
            return result.get("tracks", {}).get("items", [])
        return self._offline_search(query, limit, kind="track")

    def search_albums(self, query, limit=10):
        if self.is_live:
            result = self._safe_live(
                lambda: self._client().search(q=query, type="album", limit=limit), {}
            )
            return result.get("albums", {}).get("items", [])
        return self._offline_search(query, limit, kind="album")

    # sample-catalogue items use made-up ids with an underscore in them
    # (e.g. "art_kendrick"). real spotify ids never have one. so we serve those
    # from the offline catalogue even in live mode, and otherwise ask spotify
    # and fall back to offline if the live call comes up empty.

    def _is_sample_id(self, spotify_id):
        return "_" in (spotify_id or "")

    def get_artist_details(self, spotify_id):
        if self.is_live and not self._is_sample_id(spotify_id):
            data = self._safe_live(lambda: self._client().artist(spotify_id), None)
            if data:
                return data
        artist = self._offline_find_artist(spotify_id)
        return sample_catalog.artist_summary(artist) if artist else None

    def get_album_details(self, spotify_id):
        if self.is_live and not self._is_sample_id(spotify_id):
            data = self._safe_live(lambda: self._client().album(spotify_id), None)
            if data:
                return data
        return self._offline_album_details(spotify_id)

    def get_track_details(self, spotify_id):
        if self.is_live and not self._is_sample_id(spotify_id):
            data = self._safe_live(lambda: self._client().track(spotify_id), None)
            if data:
                return data
        return self._offline_track_details(spotify_id)

    def get_artist_albums(self, spotify_id):
        """all albums for an artist (used to build the detail page).

        spotify's albums endpoint is fussy about ``limit`` (some values get
        rejected for certain artists), so we keep it small and safe.
        """
        if self.is_live and not self._is_sample_id(spotify_id):
            result = self._safe_live(
                lambda: self._client().artist_albums(spotify_id, limit=10), {}
            )
            if result.get("items"):
                return result["items"]
        artist = self._offline_find_artist(spotify_id)
        if not artist:
            return []
        return [sample_catalog.album_summary(a, artist) for a in artist["_albums"]]

    def _offline_find_artist(self, spotify_id):
        for artist in sample_catalog.ARTISTS:
            if artist["id"] == spotify_id:
                return artist
        return None

    def _offline_album_details(self, spotify_id):
        for artist in sample_catalog.ARTISTS:
            for album in artist["_albums"]:
                if album["id"] == spotify_id:
                    return sample_catalog.album_summary(album, artist)
        return None

    def _offline_track_details(self, spotify_id):
        for artist, album, track in sample_catalog.iter_all_tracks():
            if track["id"] == spotify_id:
                return sample_catalog.track_summary(track, artist, album)
        return None

    def _offline_search(self, query, limit, kind):
        # search the sample catalogue. matches names + genres, case-insensitive.
        query = (query or "").lower().strip()
        results = []

        if kind == "artist":
            for artist in sample_catalog.ARTISTS:
                text = artist["name"].lower() + " " + " ".join(artist["genres"])
                if query in text:
                    results.append(sample_catalog.artist_summary(artist))

        elif kind == "album":
            for artist in sample_catalog.ARTISTS:
                for album in artist["_albums"]:
                    if query in album["name"].lower() or query in artist["name"].lower():
                        results.append(sample_catalog.album_summary(album, artist))

        else:  # tracks
            for artist, album, track in sample_catalog.iter_all_tracks():
                text = track["name"].lower() + " " + artist["name"].lower()
                if query in text:
                    results.append(sample_catalog.track_summary(track, artist, album))

        return results[:limit]
