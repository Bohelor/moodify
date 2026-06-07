"""url routing for the music app.

each ``path(...)`` line wires a web address to a view function. the ``name`` is
a nickname we use in templates and redirects so we never hard-code urls.
"""

from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),

    # browsing and search
    path("genre/<str:genre>/", views.browse_genre, name="browse_genre"),
    path("mood/<str:mood>/", views.browse_mood, name="browse_mood"),
    path("search/", views.search, name="search"),

    # detail pages
    path("artist/<str:spotify_id>/", views.artist_detail, name="artist_detail"),
    path("album/<str:spotify_id>/", views.album_detail, name="album_detail"),
    path("track/<str:spotify_id>/", views.track_detail, name="track_detail"),

    # favourites
    path("favourites/", views.favourites, name="favourites"),
    path("favourite/<str:kind>/<str:spotify_id>/", views.toggle_favourite, name="toggle_favourite"),

    # accounts
    path("register/", views.register, name="register"),
    path("profile/edit/", views.edit_profile, name="edit_profile"),
    path("user/<str:username>/", views.profile, name="profile"),

    # social
    path("people/", views.people, name="people"),
    path("follow/<str:username>/", views.toggle_follow, name="toggle_follow"),
    path("feed/", views.feed, name="feed"),

    # recommendations
    path("recommendations/", views.recommendations, name="recommendations"),
]
