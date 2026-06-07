"""a small offline music catalogue, shaped just like spotify api responses.

this does two jobs:

it's what :class:`SpotifyClient` falls back to when there are no real spotify
keys, so the whole app works offline.


every dict here copies the bits of a real spotify object we care about, so the
same ``Model.fetch_from_spotify(...)`` code handles live and offline data the
exact same way."""

from __future__ import annotations


def _img(seed: str) -> list[dict]:
    # a stable placeholder image url (picsum gives the same image per seed)
    return [{"url": f"https://picsum.photos/seed/{seed}/300", "height": 300, "width": 300}]


# each artist carries nested ``_albums`` (each with nested ``_tracks``). the
# spotifyclient flattens these into the same shapes the real api returns.
ARTISTS: list[dict] = [
    {
        "id": "art_radiohead",
        "name": "[Sample] Radiohead",
        "genres": ["alternative rock", "experimental", "rock"],
        "popularity": 82,
        "images": _img("radiohead"),
        "_albums": [
            {
                "id": "alb_okcomputer",
                "name": "[Sample] OK Computer",
                "album_type": "album",
                "release_date": "1997-05-21",
                "images": _img("okcomputer"),
                "_tracks": [
                    {"id": "trk_airbag", "name": "Airbag", "duration_ms": 284000, "track_number": 1},
                    {"id": "trk_paranoid", "name": "Paranoid Android", "duration_ms": 383000, "track_number": 2},
                    {"id": "trk_karma", "name": "Karma Police", "duration_ms": 261000, "track_number": 6},
                ],
            },
            {
                "id": "alb_inrainbows",
                "name": "[Sample] In Rainbows",
                "album_type": "album",
                "release_date": "2007-10-10",
                "images": _img("inrainbows"),
                "_tracks": [
                    {"id": "trk_15step", "name": "15 Step", "duration_ms": 237000, "track_number": 1},
                    {"id": "trk_nude", "name": "Nude", "duration_ms": 255000, "track_number": 3},
                    {"id": "trk_reckoner", "name": "Reckoner", "duration_ms": 290000, "track_number": 7},
                ],
            },
        ],
    },
    {
        "id": "art_kendrick",
        "name": "[Sample] Kendrick Lamar",
        "genres": ["hip hop", "rap", "west coast rap"],
        "popularity": 90,
        "images": _img("kendrick"),
        "_albums": [
            {
                "id": "alb_damn",
                "name": "[Sample] DAMN.",
                "album_type": "album",
                "release_date": "2017-04-14",
                "images": _img("damn"),
                "_tracks": [
                    {"id": "trk_dna", "name": "DNA.", "duration_ms": 185000, "track_number": 2},
                    {"id": "trk_humble", "name": "HUMBLE.", "duration_ms": 177000, "track_number": 8},
                    {"id": "trk_loyalty", "name": "LOYALTY.", "duration_ms": 227000, "track_number": 7},
                ],
            },
            {
                "id": "alb_gkmc",
                "name": "[Sample] good kid, m.A.A.d city",
                "album_type": "album",
                "release_date": "2012-10-22",
                "images": _img("gkmc"),
                "_tracks": [
                    {"id": "trk_swimming", "name": "Swimming Pools (Drank)", "duration_ms": 313000, "track_number": 9},
                    {"id": "trk_bitch", "name": "Bitch, Don't Kill My Vibe", "duration_ms": 310000, "track_number": 4},
                ],
            },
        ],
    },
    {
        "id": "art_metallica",
        "name": "[Sample] Metallica",
        "genres": ["heavy metal", "metal", "thrash metal"],
        "popularity": 84,
        "images": _img("metallica"),
        "_albums": [
            {
                "id": "alb_masterofpuppets",
                "name": "[Sample] Master of Puppets",
                "album_type": "album",
                "release_date": "1986-03-03",
                "images": _img("masterofpuppets"),
                "_tracks": [
                    {"id": "trk_battery", "name": "Battery", "duration_ms": 312000, "track_number": 1},
                    {"id": "trk_mop", "name": "Master of Puppets", "duration_ms": 515000, "track_number": 2},
                    {"id": "trk_sanitarium", "name": "Welcome Home (Sanitarium)", "duration_ms": 388000, "track_number": 5},
                ],
            },
        ],
    },
    {
        "id": "art_daftpunk",
        "name": "[Sample] Daft Punk",
        "genres": ["electronic", "french house", "house"],
        "popularity": 80,
        "images": _img("daftpunk"),
        "_albums": [
            {
                "id": "alb_discovery",
                "name": "[Sample] Discovery",
                "album_type": "album",
                "release_date": "2001-03-12",
                "images": _img("discovery"),
                "_tracks": [
                    {"id": "trk_onemoretime", "name": "One More Time", "duration_ms": 320000, "track_number": 1},
                    {"id": "trk_harderbetter", "name": "Harder, Better, Faster, Stronger", "duration_ms": 224000, "track_number": 3},
                    {"id": "trk_digitallove", "name": "Digital Love", "duration_ms": 301000, "track_number": 4},
                ],
            },
            {
                "id": "alb_ram",
                "name": "[Sample] Random Access Memories",
                "album_type": "album",
                "release_date": "2013-05-17",
                "images": _img("ram"),
                "_tracks": [
                    {"id": "trk_getlucky", "name": "Get Lucky", "duration_ms": 369000, "track_number": 8},
                    {"id": "trk_instant", "name": "Instant Crush", "duration_ms": 337000, "track_number": 5},
                ],
            },
        ],
    },
    {
        "id": "art_taylorswift",
        "name": "[Sample] Taylor Swift",
        "genres": ["pop", "indie pop"],
        "popularity": 98,
        "images": _img("taylorswift"),
        "_albums": [
            {
                "id": "alb_1989",
                "name": "[Sample] 1989",
                "album_type": "album",
                "release_date": "2014-10-27",
                "images": _img("1989"),
                "_tracks": [
                    {"id": "trk_blankspace", "name": "Blank Space", "duration_ms": 231000, "track_number": 2},
                    {"id": "trk_styles", "name": "Style", "duration_ms": 231000, "track_number": 3},
                    {"id": "trk_wildest", "name": "Wildest Dreams", "duration_ms": 220000, "track_number": 9},
                ],
            },
        ],
    },
    {
        "id": "art_aphextwin",
        "name": "[Sample] Aphex Twin",
        "genres": ["experimental", "idm", "electronic"],
        "popularity": 67,
        "images": _img("aphextwin"),
        "_albums": [
            {
                "id": "alb_sawii",
                "name": "[Sample] Selected Ambient Works 85-92",
                "album_type": "album",
                "release_date": "1992-11-09",
                "images": _img("sawii"),
                "_tracks": [
                    {"id": "trk_xtal", "name": "Xtal", "duration_ms": 293000, "track_number": 1},
                    {"id": "trk_tha", "name": "Tha", "duration_ms": 543000, "track_number": 4},
                ],
            },
        ],
    },
]


# little helpers used by the spotifyclient offline backend and the seeder

def artist_summary(artist: dict) -> dict:
    # a spotify artist object, minus the private ``_albums`` payload
    return {k: v for k, v in artist.items() if not k.startswith("_")}


def album_summary(album: dict, artist: dict) -> dict:
    # a spotify album object with an ``artists`` reference, no nested tracks
    summary = {k: v for k, v in album.items() if not k.startswith("_")}
    summary["artists"] = [{"id": artist["id"], "name": artist["name"]}]
    return summary


def track_summary(track: dict, artist: dict, album: dict) -> dict:
    # a spotify track object with nested artist + album references
    summary = {k: v for k, v in track.items() if not k.startswith("_")}
    summary.setdefault("preview_url", None)
    summary["artists"] = [{"id": artist["id"], "name": artist["name"]}]
    summary["album"] = album_summary(album, artist)
    return summary


def iter_all_tracks():
    # yield ``(artist, album, track)`` for every track in the catalogue
    for artist in ARTISTS:
        for album in artist["_albums"]:
            for track in album["_tracks"]:
                yield artist, album, track
