"""admin site setup.

registering a model here makes it editable in django's built-in admin panel
(at /admin/). ``list_display`` picks which columns show up in the list view.
"""

from django.contrib import admin

from .models import Album, Artist, Favourite, Follow, Profile, Track


@admin.register(Artist)
class ArtistAdmin(admin.ModelAdmin):
    list_display = ["name", "popularity", "last_updated"]
    search_fields = ["name"]


@admin.register(Album)
class AlbumAdmin(admin.ModelAdmin):
    list_display = ["title", "artist", "release_year", "album_type"]
    list_filter = ["album_type"]
    search_fields = ["title"]


@admin.register(Track)
class TrackAdmin(admin.ModelAdmin):
    list_display = ["title", "artist", "album", "track_number"]
    search_fields = ["title"]


@admin.register(Favourite)
class FavouriteAdmin(admin.ModelAdmin):
    list_display = ["user", "kind", "item", "saved_at"]


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ["follower", "followee", "created_at"]


admin.site.register(Profile)
