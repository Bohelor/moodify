"""shared pytest fixtures.

a *fixture* is a ready-made object a test can grab just by naming it as an
argument. pytest builds a fresh one for each test, so tests never step on each
other.
"""

import pytest
from django.contrib.auth.models import User

from music.models import Album, Artist, Track


@pytest.fixture(autouse=True)
def force_offline_spotify(settings):
    """run every test against the offline catalogue, never the real spotify api.

    ``autouse=True`` means this runs for every test automatically. it blanks the
    spotify keys so the client stays offline even if you've got real keys in a
    local .env. the tests that check live behaviour pass their own keys and
    inject a mock instead.
    """
    settings.SPOTIFY_CLIENT_ID = ""
    settings.SPOTIFY_CLIENT_SECRET = ""


@pytest.fixture
def user(db):
    # a normal user you can log in. the ``db`` arg gives database access.
    return User.objects.create_user(username="tester", password="pw12345!")


@pytest.fixture
def other_user(db):
    return User.objects.create_user(username="friend", password="pw12345!")


@pytest.fixture
def artist(db):
    return Artist.objects.create(
        spotify_id="art_test",
        name="Test Band",
        genres=["rock", "indie"],
        popularity=70,
    )


@pytest.fixture
def album(db, artist):
    return Album.objects.create(
        spotify_id="alb_test",
        title="Test Album",
        release_year=2020,
        artist=artist,
    )


@pytest.fixture
def track(db, artist, album):
    return Track.objects.create(
        spotify_id="trk_test",
        title="Test Song",
        duration_ms=185000,
        track_number=1,
        artist=artist,
        album=album,
    )
