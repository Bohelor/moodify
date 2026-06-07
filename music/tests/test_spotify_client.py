"""tests for spotifyclient.

these run totally offline. the live (real-internet) path is checked with a
*mock*: a fake spotipy object that records the calls made to it, so we never
actually touch the real spotify api.
"""

from unittest.mock import MagicMock

from music.services.spotify_client import SpotifyClient


def test_is_live_false_without_keys():
    client = SpotifyClient(client_id="", client_secret="")
    assert client.is_live is False


def test_offline_search_artists_finds_match():
    client = SpotifyClient(client_id="", client_secret="")
    results = client.search_artists("kendrick")
    assert any(a["name"] == "[Sample] Kendrick Lamar" for a in results)


def test_offline_search_is_case_insensitive():
    client = SpotifyClient(client_id="", client_secret="")
    assert client.search_artists("METALLICA")
    assert client.search_artists("metallica")


def test_offline_search_no_match_returns_empty():
    client = SpotifyClient(client_id="", client_secret="")
    assert client.search_artists("zzzznotreal") == []


def test_offline_get_artist_details():
    client = SpotifyClient(client_id="", client_secret="")
    data = client.get_artist_details("art_daftpunk")
    assert data["name"] == "[Sample] Daft Punk"


def test_offline_search_tracks():
    client = SpotifyClient(client_id="", client_secret="")
    results = client.search_tracks("HUMBLE")
    assert results
    assert results[0]["artists"][0]["name"] == "[Sample] Kendrick Lamar"


def test_is_live_true_with_keys():
    client = SpotifyClient(client_id="abc", client_secret="xyz")
    assert client.is_live is True


def test_live_search_artists_calls_spotipy():
    client = SpotifyClient(client_id="abc", client_secret="xyz")
    # drop in a fake spotipy object instead of calling spotify for real
    fake = MagicMock()
    fake.search.return_value = {"artists": {"items": [{"id": "1", "name": "Queen"}]}}
    client._spotify = fake

    results = client.search_artists("queen")

    fake.search.assert_called_once_with(q="queen", type="artist", limit=10)
    assert results[0]["name"] == "Queen"


def test_refresh_token_clears_old_and_reauthenticates(monkeypatch):
    client = SpotifyClient(client_id="abc", client_secret="xyz")
    client._spotify = MagicMock()
    client.access_token = "old-token"

    # swap authenticate() for a fake that just records it was called
    calls = []
    monkeypatch.setattr(client, "authenticate", lambda: calls.append(True))

    client.refresh_token()

    assert client._spotify is None        # old connection got thrown away
    assert client.access_token is None
    assert calls == [True]                # and a fresh login was attempted
