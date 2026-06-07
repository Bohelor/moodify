"""tests for the views (the http layer).

``client`` is pytest-django's fake browser: it fires requests at the app and
hands back the response, no real web server needed.
"""

import pytest

from music.models import Favourite, Follow


def test_home_page_loads(client, db):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Moodify" in response.content


def test_browse_genre_page(client, artist):
    response = client.get("/genre/rock/")
    assert response.status_code == 200
    assert b"Test Band" in response.content


def test_search_uses_offline_catalogue(client, db):
    response = client.get("/search/", {"q": "metallica", "kind": "artist"})
    assert response.status_code == 200
    assert b"Metallica" in response.content


def test_artist_detail_creates_db_row(client, db):
    # opening a detail page should fetch + store the artist locally
    from music.models import Artist
    response = client.get("/artist/art_radiohead/")
    assert response.status_code == 200
    assert Artist.objects.filter(spotify_id="art_radiohead").exists()


def test_favourites_requires_login(client, db):
    response = client.get("/favourites/")
    # anonymous users get bounced to the login page
    assert response.status_code == 302
    assert "/accounts/login/" in response.url


def test_favourites_page_when_logged_in(client, user):
    client.force_login(user)
    response = client.get("/favourites/")
    assert response.status_code == 200


def test_toggle_favourite_adds_then_removes(client, user, artist):
    client.force_login(user)
    url = f"/favourite/artist/{artist.spotify_id}/"

    # first POST adds the favourite
    client.post(url, {"next": "/favourites/"})
    assert Favourite.objects.filter(user=user, artist=artist).exists()

    # second POST takes it away again
    client.post(url, {"next": "/favourites/"})
    assert not Favourite.objects.filter(user=user, artist=artist).exists()


def test_register_creates_user_and_profile(client, db):
    from django.contrib.auth.models import User
    response = client.post("/register/", {
        "username": "newbie",
        "email": "newbie@example.com",
        "password1": "Sup3rSecret!",
        "password2": "Sup3rSecret!",
    })
    assert response.status_code == 302  # redirect home after signing up
    user = User.objects.get(username="newbie")
    assert hasattr(user, "profile")


def test_toggle_follow(client, user, other_user):
    client.force_login(user)
    url = f"/follow/{other_user.username}/"

    client.post(url)
    assert Follow.objects.filter(follower=user, followee=other_user).exists()

    client.post(url)
    assert not Follow.objects.filter(follower=user, followee=other_user).exists()


def test_recommendations_page_logged_in(client, user, artist):
    client.force_login(user)
    response = client.get("/recommendations/")
    assert response.status_code == 200


def test_profile_page_shows_username(client, user):
    response = client.get(f"/user/{user.username}/")
    assert response.status_code == 200
    assert user.username.encode() in response.content
