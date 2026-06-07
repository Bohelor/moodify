"""the database tables for moodify.

each class here turns into one table. they follow the uml from the proposal.
django already gives us a ``User`` table (username, email, hashed password) so
we just reuse it and bolt on a ``Profile`` table for the extra stuff.

how everything connects:

    user  --1:1--  profile
    user  --1:*--  favourite  --*:1--  track / artist / album
    user  --*:*--  user        (users follow users, via follow)
    artist --1:*-- album --1:*-- track
"""

from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


class Profile(models.Model):
    """extra stuff about a user that django's User table doesn't keep."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    bio = models.TextField(blank=True, default="")
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    favourite_mood = models.CharField(max_length=50, blank=True, default="")
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Profile of {self.user.username}"

    def get_favourites(self):
        # everything this user has saved
        return self.user.favourites.all()

    def get_following(self):
        # people this user follows
        return User.objects.filter(followers__follower=self.user)

    def get_followers(self):
        # people who follow this user
        return User.objects.filter(following__followee=self.user)


class Artist(models.Model):
    """a musical artist. the data comes from spotify and we store it here."""

    spotify_id = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=255)
    # spotify gives genres as a list of words, e.g. ["rock", "pop"]
    genres = models.JSONField(default=list, blank=True)
    popularity = models.PositiveIntegerField(default=0)
    image_url = models.URLField(blank=True, default="")
    last_updated = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-popularity", "name"]

    def __str__(self):
        return self.name

    @classmethod
    def fetch_from_spotify(cls, data):
        """make or update an artist from a spotify-shaped dict.

        ``update_or_create`` finds the row with this ``spotify_id`` and updates
        it, or makes a new one if there isn't one. so we never store the same
        artist twice.
        """
        images = data.get("images") or []
        image_url = images[0]["url"] if images else ""
        defaults = {
            "name": data.get("name", ""),
            "image_url": image_url,
            "last_updated": timezone.now(),
        }
        # spotify only hands genres/popularity to some access levels (not ours
        # for live artists). only save them when they're actually there, so a
        # blank live response doesn't wipe out good data we already had.
        if data.get("genres"):
            defaults["genres"] = data["genres"]
        if data.get("popularity") is not None:
            defaults["popularity"] = data["popularity"]
        artist, _created = cls.objects.update_or_create(
            spotify_id=data["id"], defaults=defaults,
        )
        return artist

    def update_popularity(self, new_value):
        # set a new score, clamped to 0..100
        self.popularity = max(0, min(100, int(new_value)))
        self.last_updated = timezone.now()
        self.save()

    def recompute_popularity(self):
        """work out moodify's own community rating (0-100).

        spotify won't give popularity to dev apps anymore, so we just make our
        own — like rateyourmusic, where the rating comes from the community.
        every user who saves this artist (or one of their albums/tracks) bumps
        it up. we start at a baseline of 50 so it's never shown as 0, and cap
        it at 100.
        """
        favourites = Favourite.objects.filter(
            models.Q(artist=self)
            | models.Q(album__artist=self)
            | models.Q(track__artist=self)
        ).count()
        self.popularity = min(100, 50 + 5 * favourites)
        self.save()

    def get_albums(self):
        return self.albums.all()

    def get_top_tracks(self, limit=5):
        return self.tracks.all()[:limit]

    def primary_genre(self):
        return self.genres[0] if self.genres else ""


class Album(models.Model):
    """an album. each one belongs to a single artist."""

    spotify_id = models.CharField(max_length=64, unique=True)
    title = models.CharField(max_length=255)
    cover_url = models.URLField(blank=True, default="")
    release_year = models.PositiveIntegerField(null=True, blank=True)
    album_type = models.CharField(max_length=20, default="album")
    artist = models.ForeignKey(Artist, on_delete=models.CASCADE, related_name="albums")

    class Meta:
        ordering = ["-release_year", "title"]

    def __str__(self):
        return self.title

    @classmethod
    def fetch_from_spotify(cls, data, artist):
        images = data.get("images") or []
        cover_url = images[0]["url"] if images else ""
        # spotify dates look like "1997-05-21" — we only care about the year
        release_date = data.get("release_date", "")
        release_year = int(release_date[:4]) if release_date[:4].isdigit() else None
        album, _created = cls.objects.update_or_create(
            spotify_id=data["id"],
            defaults={
                "title": data.get("name", ""),
                "cover_url": cover_url,
                "release_year": release_year,
                "album_type": data.get("album_type", "album"),
                "artist": artist,
            },
        )
        return album

    def get_tracks(self):
        return self.tracks.all()

    def get_artist(self):
        return self.artist


class Track(models.Model):
    """a single song. belongs to one artist and (usually) one album."""

    spotify_id = models.CharField(max_length=64, unique=True)
    title = models.CharField(max_length=255)
    duration_ms = models.PositiveIntegerField(default=0)
    preview_url = models.URLField(blank=True, default="")
    track_number = models.PositiveIntegerField(default=1)
    artist = models.ForeignKey(Artist, on_delete=models.CASCADE, related_name="tracks")
    album = models.ForeignKey(
        Album, on_delete=models.CASCADE, related_name="tracks", null=True, blank=True
    )

    class Meta:
        ordering = ["album", "track_number"]

    def __str__(self):
        return self.title

    @classmethod
    def fetch_from_spotify(cls, data, artist, album):
        track, _created = cls.objects.update_or_create(
            spotify_id=data["id"],
            defaults={
                "title": data.get("name", ""),
                "duration_ms": data.get("duration_ms", 0),
                "preview_url": data.get("preview_url") or "",
                "track_number": data.get("track_number", 1),
                "artist": artist,
                "album": album,
            },
        )
        return track

    def get_artist(self):
        return self.artist

    def get_album(self):
        return self.album

    def format_duration(self):
        # turn milliseconds into something like "3:45"
        total_seconds = self.duration_ms // 1000
        minutes = total_seconds // 60
        seconds = total_seconds % 60
        return f"{minutes}:{seconds:02d}"


class Favourite(models.Model):
    """something a user saved to their library.

    only one of ``track`` / ``artist`` / ``album`` is filled in, the other two
    stay empty. that way one table can hold a favourite of any of the 3 kinds.
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="favourites")
    track = models.ForeignKey(Track, on_delete=models.CASCADE, null=True, blank=True)
    artist = models.ForeignKey(Artist, on_delete=models.CASCADE, null=True, blank=True)
    album = models.ForeignKey(Album, on_delete=models.CASCADE, null=True, blank=True)
    saved_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-saved_at"]

    def __str__(self):
        return f"{self.user.username} likes {self.item}"

    @property
    def item(self):
        # whichever of track/artist/album this favourite actually points at
        return self.track or self.artist or self.album

    @property
    def kind(self):
        if self.track_id:
            return "track"
        if self.artist_id:
            return "artist"
        return "album"

    @classmethod
    def get_user_favourites(cls, user):
        return cls.objects.filter(user=user)

    def remove(self):
        self.delete()


class Follow(models.Model):
    """one user following another."""

    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name="following")
    followee = models.ForeignKey(User, on_delete=models.CASCADE, related_name="followers")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]
        # you can't follow the same person twice
        unique_together = ["follower", "followee"]

    def __str__(self):
        return f"{self.follower.username} follows {self.followee.username}"

    @classmethod
    def follow_user(cls, follower, followee):
        # start following someone (skips following yourself or doubling up)
        if follower == followee:
            return None
        follow, _created = cls.objects.get_or_create(follower=follower, followee=followee)
        return follow

    @classmethod
    def unfollow_user(cls, follower, followee):
        cls.objects.filter(follower=follower, followee=followee).delete()

    @classmethod
    def get_feed(cls, user, limit=30):
        # recent favourites from everyone this user follows
        followed_people = cls.objects.filter(follower=user).values_list("followee_id", flat=True)
        return (
            Favourite.objects.filter(user_id__in=followed_people)
            .order_by("-saved_at")[:limit]
        )
