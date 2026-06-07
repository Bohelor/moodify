"""views: each function here handles one page or one button press.

a view takes the incoming ``request`` and gives back a page (via ``render``)
or a redirect somewhere else.
"""

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProfileForm, RegisterForm, SearchForm
from .models import Album, Artist, Favourite, Follow, Track
from .services.genre_lookup import fetch_genres
from .services.recommenders import ArtistRecommender, GenreRecommender
from .services.spotify_client import SpotifyClient

# a handful of genres to show as browse buttons on the home page
GENRES = ["rock", "rap", "metal", "pop", "electronic", "experimental"]

# each mood points at one or more genres. used by the mood-browse page.
MOODS = {
    "happy": ["pop", "house"],
    "chill": ["experimental", "idm"],
    "sad": ["alternative rock"],
    "energetic": ["metal", "rap"],
}


def _spotify():
    # make a spotify client (live if keys are set, offline otherwise)
    return SpotifyClient()


def home(request):
    # landing page: genres, moods and the most popular artists
    popular_artists = Artist.objects.all()[:8]
    return render(request, "music/home.html", {
        "genres": GENRES,
        "moods": MOODS.keys(),
        "popular_artists": popular_artists,
    })


def browse_genre(request, genre):
    # every artist whose genre list contains this genre
    artists = [a for a in Artist.objects.all() if genre in a.genres]
    return render(request, "music/browse.html", {
        "title": f"Genre: {genre}",
        "artists": artists,
    })


def browse_mood(request, mood):
    # artists matching any genre tied to this mood
    wanted_genres = MOODS.get(mood, [])
    artists = []
    for artist in Artist.objects.all():
        if set(artist.genres) & set(wanted_genres):
            artists.append(artist)
    return render(request, "music/browse.html", {
        "title": f"Mood: {mood}",
        "artists": artists,
    })


def search(request):
    # search spotify (or the offline catalogue) for artists/tracks/albums
    form = SearchForm(request.GET or None)
    results = []
    kind = "artist"

    if form.is_valid():
        query = form.cleaned_data["q"]
        kind = form.cleaned_data["kind"] or "artist"
        client = _spotify()
        if kind == "artist":
            results = client.search_artists(query)
        elif kind == "track":
            results = client.search_tracks(query)
        else:
            results = client.search_albums(query)

    return render(request, "music/search.html", {
        "form": form,
        "results": results,
        "kind": kind,
    })


def artist_detail(request, spotify_id):
    # show one artist, pulling fresh data from spotify and storing it
    client = _spotify()
    data = client.get_artist_details(spotify_id)
    if not data:
        return redirect("home")

    artist = Artist.fetch_from_spotify(data)

    # spotify won't give genres to dev apps, so the first time we see a live
    # artist we grab them from musicbrainz instead (our second api).
    if client.is_live and not artist.genres:
        genres = fetch_genres(artist.name)
        if genres:
            artist.genres = genres
            artist.save()

    # also pull in the artist's albums and their tracks
    for album_data in client.get_artist_albums(spotify_id):
        album = Album.fetch_from_spotify(album_data, artist)
        details = client.get_album_details(album.spotify_id) or {}
        for track_data in details.get("tracks", {}).get("items", []):
            Track.fetch_from_spotify(track_data, artist, album)

    # refresh our community rating now everything's saved
    artist.recompute_popularity()

    is_favourite = False
    if request.user.is_authenticated:
        is_favourite = Favourite.objects.filter(user=request.user, artist=artist).exists()

    return render(request, "music/artist_detail.html", {
        "artist": artist,
        "albums": artist.get_albums(),
        "is_favourite": is_favourite,
    })


def album_detail(request, spotify_id):
    client = _spotify()
    data = client.get_album_details(spotify_id)
    if not data:
        return redirect("home")

    artist = Artist.fetch_from_spotify(client.get_artist_details(data["artists"][0]["id"]))
    album = Album.fetch_from_spotify(data, artist)
    for track_data in data.get("tracks", {}).get("items", []):
        Track.fetch_from_spotify(track_data, artist, album)

    is_favourite = False
    if request.user.is_authenticated:
        is_favourite = Favourite.objects.filter(user=request.user, album=album).exists()

    return render(request, "music/album_detail.html", {
        "album": album,
        "tracks": album.get_tracks(),
        "is_favourite": is_favourite,
    })


def track_detail(request, spotify_id):
    client = _spotify()
    data = client.get_track_details(spotify_id)
    if not data:
        return redirect("home")

    artist = Artist.fetch_from_spotify(client.get_artist_details(data["artists"][0]["id"]))
    album = None
    if data.get("album"):
        album = Album.fetch_from_spotify(data["album"], artist)
    track = Track.fetch_from_spotify(data, artist, album)

    is_favourite = False
    if request.user.is_authenticated:
        is_favourite = Favourite.objects.filter(user=request.user, track=track).exists()

    return render(request, "music/track_detail.html", {
        "track": track,
        "is_favourite": is_favourite,
    })


@login_required
def toggle_favourite(request, kind, spotify_id):
    # add the item to favourites, or remove it if it's already there
    if request.method != "POST":
        return redirect("home")

    model = {"artist": Artist, "album": Album, "track": Track}[kind]
    obj = get_object_or_404(model, spotify_id=spotify_id)

    existing = Favourite.objects.filter(user=request.user, **{kind: obj})
    if existing.exists():
        existing.delete()
        messages.info(request, f"Removed {obj} from your favourites.")
    else:
        Favourite.objects.create(user=request.user, **{kind: obj})
        messages.success(request, f"Added {obj} to your favourites.")

    # saving/removing changes the related artist's community rating
    related_artist = obj if kind == "artist" else obj.artist
    related_artist.recompute_popularity()

    return redirect(request.POST.get("next", "favourites"))


@login_required
def favourites(request):
    # the logged-in user's personal library
    items = Favourite.get_user_favourites(request.user)
    return render(request, "music/favourites.html", {"favourites": items})


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # log the new user straight in
            messages.success(request, "Welcome to Moodify!")
            return redirect("home")
    else:
        form = RegisterForm()
    return render(request, "registration/register.html", {"form": form})


@login_required
def edit_profile(request):
    profile = request.user.profile
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect("profile", username=request.user.username)
    else:
        form = ProfileForm(instance=profile)
    return render(request, "music/edit_profile.html", {"form": form})


def profile(request, username):
    # public profile page for any user
    profile_user = get_object_or_404(User, username=username)
    is_following = False
    if request.user.is_authenticated and request.user != profile_user:
        is_following = Follow.objects.filter(
            follower=request.user, followee=profile_user
        ).exists()

    return render(request, "music/profile.html", {
        "profile_user": profile_user,
        "favourites": Favourite.get_user_favourites(profile_user)[:12],
        "is_following": is_following,
    })


@login_required
def toggle_follow(request, username):
    if request.method != "POST":
        return redirect("home")
    other = get_object_or_404(User, username=username)

    if Follow.objects.filter(follower=request.user, followee=other).exists():
        Follow.unfollow_user(request.user, other)
        messages.info(request, f"You unfollowed {other.username}.")
    else:
        Follow.follow_user(request.user, other)
        messages.success(request, f"You are now following {other.username}.")

    return redirect("profile", username=username)


@login_required
def feed(request):
    # recent favourites from everyone the user follows
    items = Follow.get_feed(request.user)
    return render(request, "music/feed.html", {"feed_items": items})


@login_required
def people(request):
    # list other users you could follow
    others = User.objects.exclude(id=request.user.id).order_by("username")
    following_ids = Follow.objects.filter(follower=request.user).values_list(
        "followee_id", flat=True
    )
    return render(request, "music/people.html", {
        "people": others,
        "following_ids": set(following_ids),
    })


@login_required
def recommendations(request):
    # two sets of recs, one from each recommender class
    genre_rec = GenreRecommender(request.user)
    artist_rec = ArtistRecommender(request.user)
    return render(request, "music/recommendations.html", {
        "by_genre": genre_rec.recommend(),
        "by_popularity": artist_rec.recommend(),
        "top_genres": set(genre_rec.preferred_genres),
    })
