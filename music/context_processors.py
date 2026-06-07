"""context processors: extra variables added to every template automatically.

registered in settings.TEMPLATES. ``nav_genres`` is used by the sidebar in
base.html, and since every page extends that, it has to always be available.
"""

from .views import GENRES


def navigation(request):
    return {"nav_genres": GENRES}
