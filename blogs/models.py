from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models


def photo_path(instance, filename):
    # Do not expose the original local filename. Storage handles collisions.
    return f"photos/{uuid4().hex}{Path(filename).suffix.lower()}"


def check_size(file):
    if file.size > 15 * 1024 * 1024:
        raise ValidationError("单张照片不能超过 15 MB。")


def photo_field(label, **kwargs):
    return models.ImageField(label, upload_to=photo_path, validators=[
        FileExtensionValidator(["jpg", "jpeg", "png", "webp"]), check_size,
    ], **kwargs)


class BlogPost(models.Model):
    title = models.CharField("标题", max_length=150)
    text = models.TextField("正文", help_text="段落之间留一个空行。")
    date_added = models.DateTimeField("发布时间", auto_now_add=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="作者",
                              on_delete=models.CASCADE, related_name="posts")
    date_updated = models.DateTimeField("修改时间", auto_now=True)
    location = models.CharField("旅行地点", blank=True, max_length=100)
    trip_date = models.DateField("旅行日期", blank=True, null=True)
    category = models.CharField("分类", max_length=24, default="旅行", db_index=True)
    summary = models.CharField("摘要", max_length=180, blank=True, help_text="留空时从正文提取。")
    cover = photo_field("文章封面", blank=True)

    class Meta:
        # The creation key resolves ties without moving an edited article to the top.
        ordering = ["-date_added", "-pk"]
        verbose_name = verbose_name_plural = "旅行日记"

    def __str__(self):
        return self.title


class Photo(models.Model):
    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name="photos")
    image = photo_field("照片")
    caption = models.CharField("图片说明", max_length=120, blank=True)
    after = models.PositiveSmallIntegerField("插在第几段后", default=0,
        help_text="0 或超过段数时放在文末。")

    class Meta:
        ordering = ["pk"]
        verbose_name = verbose_name_plural = "正文照片"


class Profile(models.Model):
    """The blog has one public profile, independent of the signed-in visitor."""
    name = models.CharField("显示名", max_length=50, blank=True)
    bio = models.TextField("个人简介", max_length=600, blank=True)
    banner = photo_field("首页背景", blank=True)
    avatar = photo_field("个人头像", blank=True)

    class Meta:
        verbose_name = verbose_name_plural = "首页资料"

    def __str__(self):
        return self.name or "首页资料"

    def save(self, *args, **kwargs):
        self.pk = 1
        return super().save(*args, **kwargs)
