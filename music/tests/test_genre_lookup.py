"""tests for the musicbrainz genre lookup.

these mock ``requests.get`` so no real network call happens — they just check
that we parse and rank the musicbrainz response the right way.
"""

from unittest.mock import MagicMock, patch

from music.services.genre_lookup import fetch_genres


def _response(payload):
    fake = MagicMock()
    fake.json.return_value = payload
    fake.raise_for_status.return_value = None
    return fake


@patch("music.services.genre_lookup.requests.get")
def test_fetch_genres_parses_and_ranks(mock_get):
    # first call = artist search, second call = genres lookup
    mock_get.side_effect = [
        _response({"artists": [{"id": "mbid-123", "name": "Marvin Gaye"}]}),
        _response({"genres": [
            {"name": "Funk", "count": 2},
            {"name": "Soul", "count": 9},
        ]}),
    ]
    genres = fetch_genres("Marvin Gaye")
    # lower-cased and ordered by count (soul has the bigger count)
    assert genres == ["soul", "funk"]


@patch("music.services.genre_lookup.requests.get")
def test_fetch_genres_falls_back_to_tags(mock_get):
    mock_get.side_effect = [
        _response({"artists": [{"id": "mbid-1", "name": "X"}]}),
        _response({"genres": []}),                       # no curated genres
        _response({"tags": [{"name": "rock", "count": 1}]}),  # but it has tags
    ]
    assert fetch_genres("X") == ["rock"]


@patch("music.services.genre_lookup.requests.get")
def test_fetch_genres_no_match_returns_empty(mock_get):
    mock_get.side_effect = [_response({"artists": []})]
    assert fetch_genres("Nobody") == []


@patch("music.services.genre_lookup.requests.get", side_effect=Exception("network down"))
def test_fetch_genres_handles_errors(mock_get):
    # any failure should degrade to an empty list, never blow up
    assert fetch_genres("Anything") == []
