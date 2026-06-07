"""``python manage.py seed_data``

fills the database with the bundled sample catalogue and makes the two accounts
the assignment asks for (admin / user1), plus a couple of extra users so the
"follow" and "feed" features have something to show. safe to run more than once
— it updates existing rows instead of making duplicates.
"""

import random

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from music.models import Album, Artist, Favourite, Follow, Track
from music.services import sample_catalog


class Command(BaseCommand):
    help = "load sample artists/albums/tracks and create demo users."

    def handle(self, *args, **options):
        self.stdout.write("Loading sample catalogue...")
        self._load_catalogue()
        self.stdout.write("Creating demo users...")
        users = self._create_users()
        self.stdout.write("Adding sample favourites and follows...")
        self._add_social(users)
        self.stdout.write("Computing community ratings...")
        for artist in Artist.objects.all():
            artist.recompute_popularity()
        self.stdout.write(self.style.SUCCESS("Done! Database seeded."))

    def _load_catalogue(self):
        for artist_data in sample_catalog.ARTISTS:
            artist = Artist.fetch_from_spotify(sample_catalog.artist_summary(artist_data))
            for album_data in artist_data["_albums"]:
                album = Album.fetch_from_spotify(
                    sample_catalog.album_summary(album_data, artist_data), artist
                )
                for track_data in album_data["_tracks"]:
                    Track.fetch_from_spotify(track_data, artist, album)

    def _create_users(self):
        accounts = [
            ("admin", "imc-admin", True),
            ("user1", "imc-user", False),
            ("maria", "imc-user", False),
            ("jonas", "imc-user", False),
        ]
        users = []
        for username, password, is_admin in accounts:
            user, created = User.objects.get_or_create(username=username)
            if created:
                user.set_password(password)
                user.email = f"{username}@example.com"
                user.is_staff = is_admin
                user.is_superuser = is_admin
                user.save()
            users.append(user)
        return users

    def _add_social(self, users):
        artists = list(Artist.objects.all())
        tracks = list(Track.objects.all())
        random.seed(42)  # same "random" picks every run, so the demo is stable

        for user in users:
            for artist in random.sample(artists, k=2):
                Favourite.objects.get_or_create(user=user, artist=artist)
            for track in random.sample(tracks, k=2):
                Favourite.objects.get_or_create(user=user, track=track)

        # everyone follows user1 (and user1 follows back) so the feed isn't empty
        user1 = User.objects.get(username="user1")
        for user in users:
            if user != user1:
                Follow.follow_user(user, user1)
                Follow.follow_user(user1, user)
