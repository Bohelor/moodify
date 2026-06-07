"""look up an artist's genres from musicbrainz.

spotify won't hand genres to dev apps anymore, so for live artists we ask
musicbrainz instead,a free, open music database that needs no api key. this
is a second networking source: one request to find the artist, then one more
to grab their genres/tags.

everything is wrapped so a slow or failed request just gives back an empty list
and never breaks the page.
"""

import requests

MB_BASE = "https://musicbrainz.org/ws/2"
# musicbrainz wants a descriptive user-agent that says who's calling
HEADERS = {"User-Agent": "Moodify/1.0 (Programming 2 student project)"}
TIMEOUT = 6


def _lookup_terms(mbid, inc):
    # fetch the "genres" or "tags" list for one musicbrainz artist id
    resp = requests.get(
        f"{MB_BASE}/artist/{mbid}",
        params={"inc": inc, "fmt": "json"},
        headers=HEADERS,
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json().get(inc, [])


def fetch_genres(artist_name, limit=5):
    """give back up to ``limit`` lower-cased genre names for an artist.

    returns an empty list if the artist isn't found or anything goes wrong.
    """
    try:
        # 1. find the artist's musicbrainz id by name
        search = requests.get(
            f"{MB_BASE}/artist",
            params={"query": f'artist:"{artist_name}"', "fmt": "json", "limit": 1},
            headers=HEADERS,
            timeout=TIMEOUT,
        )
        search.raise_for_status()
        matches = search.json().get("artists", [])
        if not matches:
            return []
        mbid = matches[0]["id"]

        # 2. prefer the curated genres, fall back to community tags
        items = _lookup_terms(mbid, "genres") or _lookup_terms(mbid, "tags")

        # keep the most-used terms first, no duplicates
        items = [g for g in items if g.get("name")]
        items.sort(key=lambda g: g.get("count", 0), reverse=True)
        names = []
        for g in items:
            name = g["name"].lower()
            if name not in names:
                names.append(name)
            if len(names) >= limit:
                break
        return names
    except Exception as error:  # noqa: BLE001 - any network/parse error
        print(f"[genre_lookup] MusicBrainz lookup failed for {artist_name!r}: {error}")
        return []
