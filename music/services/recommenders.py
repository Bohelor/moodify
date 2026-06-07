"""recommenders: suggest artists for a user."""

from abc import ABC, abstractmethod

from music.models import Artist, Favourite


class BaseRecommender(ABC):
    """shared base for every recommender. can't be used directly."""

    def __init__(self, user):
        self.user = user

    @abstractmethod
    def score_item(self, artist):
        # give an artist a number — higher means a better suggestion
        raise NotImplementedError

    @abstractmethod
    def recommend(self, limit=5):
        # return a list of suggested artists
        raise NotImplementedError

    def _saved_artist_ids(self):
        # ids of artists the user already saved (so we don't re-suggest them)
        return set(
            Favourite.objects.filter(user=self.user, artist__isnull=False)
            .values_list("artist_id", flat=True)
        )


class GenreRecommender(BaseRecommender):
    """suggest artists whose genres line up with what the user already likes."""

    def __init__(self, user):
        super().__init__(user)
        self.preferred_genres = self.get_top_genres()

    def get_top_genres(self):
        # gather the genres from the artists this user has favourited
        genres = []
        saved = Favourite.objects.filter(user=self.user, artist__isnull=False)
        for fav in saved:
            genres.extend(fav.artist.genres)
        return genres

    def score_item(self, artist):
        # how many of this artist's genres the user already likes
        score = 0
        for genre in artist.genres:
            if genre in self.preferred_genres:
                score += 1
        return score

    def recommend(self, limit=5):
        already_saved = self._saved_artist_ids()
        candidates = Artist.objects.exclude(id__in=already_saved)
        # score every candidate, keep the ones that actually match, best first
        scored = [(self.score_item(a), a) for a in candidates]
        scored = [pair for pair in scored if pair[0] > 0]
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [artist for _score, artist in scored[:limit]]


class ArtistRecommender(BaseRecommender):
    """suggest popular artists, skipping the ones the user already saved."""

    def __init__(self, user):
        super().__init__(user)
        self.saved_artists = list(self._saved_artist_ids())

    def score_item(self, artist):
        # just use the artist's rating as the score
        return artist.popularity

    def recommend(self, limit=5):
        candidates = Artist.objects.exclude(id__in=self.saved_artists)
        scored = [(self.score_item(a), a) for a in candidates]
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [artist for _score, artist in scored[:limit]]

    def find_similar(self, artist, limit=5):
        # other artists that share at least one genre with this one
        similar = []
        for other in Artist.objects.exclude(id=artist.id):
            if set(other.genres) & set(artist.genres):
                similar.append(other)
            if len(similar) >= limit:
                break
        return similar
