# Moodify

My project for Programming 2, Assignment #2. It's a music discovery web app
built with Django. You search for music through Spotify, browse by genre or
mood, save your favourites, follow other users and get a few recommendations.

It also works without any Spotify keys — there's a small built-in set of
"[Sample]" artists so the app isn't empty when you first open it. If you add
real Spotify keys it switches to live search automatically.

## What it does

- Register, log in, edit your profile (bio, avatar, favourite mood)
- Browse music by genre (rock, rap, metal, pop, electronic, experimental) or by mood
- Search Spotify for artists, tracks and albums
- Open an artist/album/track page to see the details
- Save things to your library and remove them again
- Follow other users and see their recent favourites in a feed
- A "For You" page with two kinds of recommendations
- The Django admin panel at /admin/ for managing everything

## What was used

- Python + Django (the web framework, database and admin)
- SQLite for the database
- spotipy + the Spotify Web API for music data
- MusicBrainz for artist genres (Spotify stopped giving genres to new apps)
- Bootstrap + crispy-forms for the pages
- pytest + pytest-django for the tests
- python-dotenv to keep the Spotify keys out of the code

## How to run it

You need Python 3.12 or newer.

```bash
# create a virtual environment and install the packages
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# set up the database and load the sample data + demo users
python manage.py migrate
python manage.py seed_data

# start it
python manage.py runserver
```

Then go to http://127.0.0.1:8000/ in your browser.

The repo already comes with `db.sqlite3` filled in, so the app isn't blank on
the first run. Running migrate + seed_data just rebuilds it if you ever need to.

## Logins

The seed_data command makes these accounts:

- admin / imc-admin  (this one can use /admin/)
- user1 / imc-user
- maria / imc-user
- jonas / imc-user

(maria and jonas are there so the follow/feed stuff has something to show.)

## Running the tests

```bash
pytest
```

There are 46 tests across the files in `music/tests/`. They all run offline
(Spotify is faked in the tests), so they don't need internet or keys.

## Using real Spotify (optional)

By default the app uses its built-in sample music. To turn on live Spotify
search:

1. Make a free app at https://developer.spotify.com/dashboard
2. Copy `.env.example` to `.env` and put your keys in it:

   ```
   SPOTIFY_CLIENT_ID=your_id
   SPOTIFY_CLIENT_SECRET=your_secret
   ```

3. Restart the server. It picks up the keys on its own.

The other option is to privately message my spotify keys so it can be used normally.

There's also a command that re-pings Spotify for every saved artist and updates
their rating:

```bash
python manage.py refresh_popularity
```

## A couple of notes on ratings and genres

Spotify doesn't hand out `popularity` or `genres` to development apps anymore,
so I handle both myself:

- The rating on an artist page is my own "community" score, a bit like
  RateYourMusic: it starts at 50 and goes up by 5 each time someone saves that
  artist (or one of their albums/tracks).
- For live artists I get the genres from MusicBrainz the first time you open
  their page. The "[Sample]" artists already have their genres built in, so
  genre browsing works offline too.


## Demo video

https://www.youtube.com/watch?v=TMQlZ4GU7U0
