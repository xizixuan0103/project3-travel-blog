from django.contrib import admin
from .models import BlogPost, Photo, Profile

admin.site.site_header = "山野之间 · 管理后台"
admin.site.site_title = "旅行博客"
admin.site.index_title = "管理博客"


class PhotoInline(admin.StackedInline):
    model = Photo
    extra = 0


@admin.register(BlogPost)
class PostAdmin(admin.ModelAdmin):
    list_display = ["title", "owner", "date_added", "category", "location"]
    search_fields = ["title", "text", "location"]
    readonly_fields = ["owner", "date_added", "date_updated"]
    inlines = [PhotoInline]
    actions = None

    def save_model(self, request, obj, form, change):
        if not change:
            obj.owner = request.user
        super().save_model(request, obj, form, change)

    def has_change_permission(self, request, obj=None):
        return super().has_change_permission(request, obj) and (
            obj is None or obj.owner_id == request.user.pk)

    def has_delete_permission(self, request, obj=None):
        return super().has_delete_permission(request, obj) and (
            obj is None or obj.owner_id == request.user.pk)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return not Profile.objects.exists() and super().has_add_permission(request)
