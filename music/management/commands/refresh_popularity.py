"""``python manage.py refresh_popularity``

walks through every artist in the database, pings spotify for their latest
profile (one request each — that's the repeated networking the proposal talks
about), then refreshes moodify's own community rating.

spotify won't return a popularity score to dev apps anymore, so the rating is
recomputed from our database (how many people saved the artist) instead of read
from spotify. we still make the spotify call so stuff like the artist image
stays current.
"""

from django.core.management.base import BaseCommand

from music.models import Artist
from music.services.spotify_client import SpotifyClient


class Command(BaseCommand):
    help = "refresh artist details from spotify and recompute community ratings."

    def handle(self, *args, **options):
        client = SpotifyClient()
        mode = "live Spotify" if client.is_live else "offline sample"
        self.stdout.write(f"Refreshing artists using {mode} data...")

        updated = 0
        for artist in Artist.objects.all():
            # repeated networking: ask spotify for the latest artist profile
            data = client.get_artist_details(artist.spotify_id)
            if data:
                Artist.fetch_from_spotify(data)
            # then recompute our own rating from the database
            artist.recompute_popularity()
            updated += 1

        self.stdout.write(self.style.SUCCESS(f"Refreshed {updated} artists."))
