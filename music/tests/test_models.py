"""tests for the models: creating rows, relationships, and the custom methods."""

import pytest

from music.models import Album, Artist, Favourite, Follow, Profile, Track


def test_profile_created_automatically(user):
    # the signal should hand every new user a profile
    assert Profile.objects.filter(user=user).exists()


def test_artist_str_and_primary_genre(artist):
    assert str(artist) == "Test Band"
    assert artist.primary_genre() == "rock"


def test_album_belongs_to_artist(album, artist):
    assert album.artist == artist
    assert album in artist.get_albums()


def test_track_relationships(track, artist, album):
    assert track.get_artist() == artist
    assert track.get_album() == album
    assert track in album.get_tracks()


def test_track_format_duration(track):
    # 185000 ms = 3 minutes 5 seconds
    assert track.format_duration() == "3:05"


def test_update_popularity_is_clamped(artist):
    artist.update_popularity(150)
    assert artist.popularity == 100
    artist.update_popularity(-20)
    assert artist.popularity == 0


def test_fetch_from_spotify_creates_then_updates(db):
    data = {"id": "art_x", "name": "X", "genres": ["pop"], "popularity": 50, "images": []}
    a1 = Artist.fetch_from_spotify(data)
    assert Artist.objects.count() == 1

    # same spotify_id -> updates the row instead of adding a new one
    data["popularity"] = 80
    a2 = Artist.fetch_from_spotify(data)
    assert a1.id == a2.id
    assert Artist.objects.count() == 1
    assert a2.popularity == 80


def test_recompute_popularity_baseline_and_growth(user, other_user, artist, track):
    # no favourites yet -> baseline of 50, never 0
    artist.recompute_popularity()
    assert artist.popularity == 50

    # a favourite on the artist adds 5
    Favourite.objects.create(user=user, artist=artist)
    artist.recompute_popularity()
    assert artist.popularity == 55

    # a favourite on one of the artist's tracks counts too (+5 more)
    Favourite.objects.create(user=other_user, track=track)
    artist.recompute_popularity()
    assert artist.popularity == 60


def test_recompute_popularity_capped_at_100(user, artist, track):
    # pile on a bunch of favourites and make sure the score stops at 100
    for i in range(20):
        u = type(user).objects.create_user(username=f"fan{i}", password="x")
        Favourite.objects.create(user=u, artist=artist)
    artist.recompute_popularity()
    assert artist.popularity == 100


def test_favourite_item_and_kind(user, track):
    fav = Favourite.objects.create(user=user, track=track)
    assert fav.item == track
    assert fav.kind == "track"


def test_get_user_favourites(user, artist, track):
    Favourite.objects.create(user=user, artist=artist)
    Favourite.objects.create(user=user, track=track)
    favourites = Favourite.get_user_favourites(user)
    assert favourites.count() == 2


def test_follow_user_and_no_self_follow(user, other_user):
    assert Follow.follow_user(user, user) is None       # can't follow yourself
    Follow.follow_user(user, other_user)
    assert Follow.objects.filter(follower=user, followee=other_user).exists()

    # following again shouldn't make a duplicate
    Follow.follow_user(user, other_user)
    assert Follow.objects.count() == 1


def test_unfollow_user(user, other_user):
    Follow.follow_user(user, other_user)
    Follow.unfollow_user(user, other_user)
    assert Follow.objects.count() == 0


def test_get_feed_shows_followed_users_favourites(user, other_user, artist):
    Follow.follow_user(user, other_user)
    Favourite.objects.create(user=other_user, artist=artist)
    feed = Follow.get_feed(user)
    assert len(feed) == 1
    assert feed[0].artist == artist
