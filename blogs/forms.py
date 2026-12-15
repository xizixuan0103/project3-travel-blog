from django import forms
from django.forms import inlineformset_factory
from .models import BlogPost, Photo, Profile


class PostForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        # The login session determines authorship, never a browser field.
        fields = ["title", "location", "trip_date", "category", "summary", "cover", "text"]
        widgets = {
            "trip_date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
            "text": forms.Textarea(attrs={"rows": 11, "placeholder": "写下旅途中的片段…"}),
            "category": forms.TextInput(attrs={"list": "categories"}),
        }


PhotoSet = inlineformset_factory(
    BlogPost, Photo, fields=("image", "caption", "after"), extra=1, can_delete=True,
    max_num=20, validate_max=True,
)


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["name", "bio", "banner", "avatar"]
        widgets = {"bio": forms.Textarea(attrs={"rows": 5})}
