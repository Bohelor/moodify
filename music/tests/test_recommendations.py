"""tests for the recommender classes (inheritance / polymorphism / scoring)."""

import pytest

from music.models import Artist, Favourite
from music.services.recommenders import (
    ArtistRecommender,
    BaseRecommender,
    GenreRecommender,
)


def test_base_recommender_is_abstract(user):
    # you shouldn't be able to make the abstract base class directly
    with pytest.raises(TypeError):
        BaseRecommender(user)


def test_genre_recommender_collects_preferred_genres(user, artist):
    Favourite.objects.create(user=user, artist=artist)  # artist has rock, indie
    rec = GenreRecommender(user)
    assert "rock" in rec.preferred_genres


def test_genre_recommender_scores_by_shared_genres(user, artist, db):
    Favourite.objects.create(user=user, artist=artist)  # likes rock + indie
    rec = GenreRecommender(user)

    rock_artist = Artist.objects.create(spotify_id="a2", name="Rockers", genres=["rock"])
    jazz_artist = Artist.objects.create(spotify_id="a3", name="Jazzers", genres=["jazz"])

    assert rec.score_item(rock_artist) == 1   # shares "rock"
    assert rec.score_item(jazz_artist) == 0   # shares nothing


def test_genre_recommender_recommends_matching_artists(user, artist, db):
    Favourite.objects.create(user=user, artist=artist)
    Artist.objects.create(spotify_id="a2", name="Rockers", genres=["rock"])
    Artist.objects.create(spotify_id="a3", name="Jazzers", genres=["jazz"])

    rec = GenreRecommender(user)
    names = [a.name for a in rec.recommend()]
    assert "Rockers" in names      # matches a genre the user likes
    assert "Jazzers" not in names  # no shared genre
    assert "Test Band" not in names  # already saved, so skipped


def test_artist_recommender_ranks_by_popularity(user, db):
    Artist.objects.create(spotify_id="a1", name="Low", popularity=10)
    Artist.objects.create(spotify_id="a2", name="High", popularity=95)

    rec = ArtistRecommender(user)
    recommended = rec.recommend()
    assert recommended[0].name == "High"   # most popular comes first


def test_artist_recommender_excludes_saved(user, artist):
    Favourite.objects.create(user=user, artist=artist)
    rec = ArtistRecommender(user)
    assert artist not in rec.recommend()


def test_find_similar_shares_a_genre(user, artist, db):
    similar_artist = Artist.objects.create(spotify_id="a2", name="Indie Pals", genres=["indie"])
    unrelated = Artist.objects.create(spotify_id="a3", name="Country", genres=["country"])

    rec = ArtistRecommender(user)
    similar = rec.find_similar(artist)
    assert similar_artist in similar
    assert unrelated not in similar


def test_both_recommenders_share_recommend_interface(user):
    # polymorphism: both expose the same recommend() method
    for rec in [GenreRecommender(user), ArtistRecommender(user)]:
        assert hasattr(rec, "recommend")
        assert isinstance(rec.recommend(), list)
