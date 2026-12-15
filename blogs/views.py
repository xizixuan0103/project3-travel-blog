import re
from collections import defaultdict

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.db.models import Q
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .forms import PhotoSet, PostForm, ProfileForm
from .models import BlogPost, Profile


def author_profile():
    return Profile.objects.filter(pk=1).first() or Profile()


def categories():
    return BlogPost.objects.order_by("category").values_list("category", flat=True).distinct()


def home(request):
    q = request.GET.get("q", "").strip()
    category = request.GET.get("category", "").strip()
    posts = BlogPost.objects.select_related("owner")
    if q:
        posts = posts.filter(Q(title__icontains=q) | Q(text__icontains=q) |
                             Q(location__icontains=q) | Q(summary__icontains=q))
    if category:
        posts = posts.filter(category=category)
    return render(request, "home.html", {
        "posts": posts, "profile": author_profile(), "categories": categories(),
        "q": q, "category": category,
    })


def about(request):
    return render(request, "about.html", {"profile": author_profile()})


def album(request):
    photos = []
    for post in BlogPost.objects.prefetch_related("photos"):
        if post.cover:
            photos.append((post.cover, post.title, post))
        photos.extend((p.image, p.caption or post.title, post) for p in post.photos.all())
    return render(request, "album.html", {"photos": photos})


def detail(request, pk):
    post = BlogPost.objects.select_related("owner").filter(pk=pk).first()
    if not post:
        return render(request, "404.html", status=404)
    paragraphs = re.split(r"\n[ \t]*\n+", post.text.replace("\r\n", "\n"))
    groups = defaultdict(list)
    for photo in post.photos.all():
        pos = photo.after if 0 < photo.after <= len(paragraphs) else len(paragraphs)
        groups[pos].append(photo)
    sections = [(p, groups[i]) for i, p in enumerate(paragraphs, 1)]
    return render(request, "detail.html", {"post": post, "sections": sections})


@login_required
def mine(request):
    return render(request, "mine.html", {"posts": request.user.posts.all()})


def owned_post(request, pk):
    # Both GET and POST pass this check before any form is bound.
    post = BlogPost.objects.filter(pk=pk).first()
    if post is None:
        return None, render(request, "404.html", status=404)
    if post.owner_id != request.user.pk:
        return None, render(request, "403.html", {"post": post}, status=403)
    return post, None


@login_required
@require_http_methods(["GET", "POST"])
def write(request, pk=None):
    if pk is None:
        post = BlogPost(owner=request.user)
    else:
        post, denied = owned_post(request, pk)
        if denied is not None:
            return denied

    data = (request.POST, request.FILES) if request.method == "POST" else ()
    form = PostForm(*data, instance=post)
    photos = PhotoSet(*data, instance=post)
    if request.method == "POST":
        valid_post = form.is_valid()
        valid_photos = photos.is_valid()
        if valid_post and valid_photos:
            with transaction.atomic():
                form.save()
                photos.save()
            messages.success(request, "修改已保存" if pk else "日记已发布")
            return redirect("detail", pk=post.pk)
    return render(request, "write.html", {
        "form": form, "photos": photos, "editing": pk is not None,
        "categories": categories(),
    })


@login_required
@require_http_methods(["GET", "POST"])
def remove(request, pk):
    post, denied = owned_post(request, pk)
    if denied is not None:
        return denied
    if request.method == "POST":
        post.delete()
        messages.success(request, "已删除这篇日记")
        return redirect("mine")
    return render(request, "remove.html", {"post": post})


@login_required
def profile(request):
    if not request.user.is_superuser:
        return render(request, "403.html", status=403)
    data = (request.POST, request.FILES) if request.method == "POST" else ()
    form = ProfileForm(*data, instance=author_profile())
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "首页资料已更新")
        return redirect("home")
    return render(request, "profile.html", {"form": form})


def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = UserCreationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("home")
    return render(request, "register.html", {"form": form})
