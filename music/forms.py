"""forms: turn what a user types on a page into validated data."""

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Profile


class RegisterForm(UserCreationForm):
    # sign-up form. reuses django's built-in one and adds an email field.
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]


class ProfileForm(forms.ModelForm):
    # lets a user edit their own profile
    MOOD_CHOICES = [
        ("", "No favourite mood"),
        ("happy", "Happy"),
        ("chill", "Chill"),
        ("sad", "Sad"),
        ("energetic", "Energetic"),
    ]
    favourite_mood = forms.ChoiceField(choices=MOOD_CHOICES, required=False)

    class Meta:
        model = Profile
        fields = ["bio", "avatar", "favourite_mood"]
        widgets = {
            "bio": forms.Textarea(attrs={"rows": 3}),
        }


class SearchForm(forms.Form):
    # the search box. ``kind`` picks artists, tracks or albums.
    KIND_CHOICES = [
        ("artist", "Artists"),
        ("track", "Tracks"),
        ("album", "Albums"),
    ]
    q = forms.CharField(label="Search", max_length=100)
    kind = forms.ChoiceField(choices=KIND_CHOICES, required=False)
