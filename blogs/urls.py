from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("album/", views.album, name="album"),
    path("about/", views.about, name="about"),
    path("profile/", views.profile, name="profile"),
    path("register/", views.register, name="register"),
    path("mine/", views.mine, name="mine"),
    path("posts/new/", views.write, name="new"),
    path("posts/<int:pk>/", views.detail, name="detail"),
    path("posts/<int:pk>/edit/", views.write, name="edit"),
    path("posts/<int:pk>/delete/", views.remove, name="remove"),
]
