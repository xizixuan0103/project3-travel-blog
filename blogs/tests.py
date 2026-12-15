"""End-to-end checks with Django's test client and an isolated database."""
from pathlib import Path
from tempfile import TemporaryDirectory

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings

from .models import BlogPost, Profile

User = get_user_model()


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class JournalTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        change = override_settings(MEDIA_ROOT=temp.name)
        change.enable()
        self.addCleanup(change.disable)
        self.alice = User.objects.create_user("Alice")
        self.bob = User.objects.create_user("Bob")
        self.post = BlogPost.objects.create(title="测试甲", text="第一段", owner=self.alice)
        self.edit = f"/posts/{self.post.pk}/edit/"
        self.delete = f"/posts/{self.post.pk}/delete/"
        self.data = {"title": "测试乙", "text": "测试第一段\n\n第二段", "category": "雪山",
                     "photos-TOTAL_FORMS": "0", "photos-INITIAL_FORMS": "0"}

    def photo(self):
        data = (Path(settings.BASE_DIR) / "static" / "snow.jpg").read_bytes()
        return SimpleUploadedFile("test.jpg", data, content_type="image/jpeg")

    def test_public_pages_and_missing_page(self):
        for path in ["/", "/album/", "/about/", "/login/", "/register/"]:
            self.assertEqual(self.client.get(path).status_code, 200)
        self.assertContains(self.client.get(f"/posts/{self.post.pk}/"), "第一段")
        self.assertContains(self.client.get("/posts/9999/"), "没有找到", status_code=404)

    def test_guest_redirected(self):
        for path in ["/posts/new/", self.edit, self.delete, "/mine/", "/profile/"]:
            for method in [self.client.get, self.client.post]:
                self.assertRedirects(method(path), "/login/?next=" + path, fetch_redirect_response=False)
        self.assertEqual(BlogPost.objects.count(), 1)

    def test_author_is_session_user_even_when_posted_owner_differs(self):
        self.client.force_login(self.bob)
        response = self.client.post("/posts/new/", {**self.data, "owner": self.alice.pk})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(BlogPost.objects.count(), 2)
        self.assertEqual(BlogPost.objects.first().owner, self.bob)

    def test_author_edit_updates_same_record_and_preserves_date(self):
        self.client.force_login(self.alice)
        self.assertContains(self.client.get(self.edit), self.post.title)
        before = self.post.date_added
        self.assertContains(self.client.post(self.edit, self.data, follow=True), "修改已保存")
        self.assertEqual(BlogPost.objects.count(), 1)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "测试乙")
        self.assertEqual(self.post.date_added, before)
        self.assertContains(self.client.get("/"), "测试乙")

    def test_other_author_cannot_edit_or_delete(self):
        self.client.force_login(self.bob)
        for path in [self.edit, self.delete]:
            self.assertEqual(self.client.get(path).status_code, 403)
            self.assertEqual(self.client.post(path, self.data).status_code, 403)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "测试甲")
        self.assertNotContains(self.client.get(f"/posts/{self.post.pk}/"), self.edit)

    def test_blank_title_and_text(self):
        self.client.force_login(self.alice)
        for key in ("title", "text"):
            res = self.client.post(self.edit, {**self.data, key: "   "})
            self.assertIn(key, res.context["form"].errors)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "测试甲")

    def test_confirm_delete(self):
        self.client.force_login(self.alice)
        self.assertContains(self.client.get(self.delete), "确认删除")
        self.assertEqual(BlogPost.objects.count(), 1)
        self.assertRedirects(self.client.post(self.delete), "/mine/")
        self.assertEqual(BlogPost.objects.count(), 0)

    def test_filter_and_sort(self):
        post = BlogPost.objects.create(title="新记录", text="查找", category="雪山",
                                       location="测试地点", owner=self.bob)
        self.assertEqual(list(self.client.get("/").context["posts"]), [post, self.post])
        result = self.client.get("/", {"q": "地点", "category": "雪山"})
        self.assertEqual(list(result.context["posts"]), [post])

    def test_upload_and_paragraph_position(self):
        self.client.force_login(self.alice)
        data = {**self.data, "cover": self.photo(), "photos-TOTAL_FORMS": "2",
                "photos-0-image": self.photo(), "photos-0-after": "1", "photos-0-caption": "甲图",
                "photos-1-image": self.photo(), "photos-1-after": "0", "photos-1-caption": "乙图"}
        res = self.client.post(self.edit, data, follow=True)
        self.assertEqual(self.post.photos.count(), 2)
        html = res.content.decode()
        self.assertLess(html.index("甲图"), html.index("第二段"))
        self.assertGreater(html.index("乙图"), html.index("第二段"))
        self.assertEqual(len(self.client.get("/album/").context["photos"]), 3)

    def test_bad_upload_rolls_back_post(self):
        self.client.force_login(self.alice)
        data = {**self.data, "photos-TOTAL_FORMS": "1", "photos-0-after": "0",
                "photos-0-image": SimpleUploadedFile("bad.png", b"broken")}
        res = self.client.post(self.edit, data)
        self.assertTrue(res.context["photos"].errors[0])
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "测试甲")

    def test_profile_restricted(self):
        self.client.force_login(self.alice)
        self.assertEqual(self.client.post("/profile/", {"name": "Test"}).status_code, 403)
        admin = User.objects.create_superuser("admin", password="local-test-only")
        self.client.force_login(admin)
        self.assertRedirects(self.client.post("/profile/", {"name": "测试站长"}), "/")
        self.assertEqual(Profile.objects.get().name, "测试站长")
        self.assertContains(self.client.get("/"), "测试站长")

    def test_registration_and_logout(self):
        password = "TestOnly_384755!"
        user = {"username": "reader", "password1": password, "password2": password}
        self.assertRedirects(self.client.post("/register/", user), "/")
        self.assertContains(self.client.get("/mine/"), "reader")
        self.assertRedirects(self.client.post("/logout/"), "/")
        self.assertRedirects(self.client.post("/login/", {"username": "reader", "password": password}), "/")

    def test_admin_adds_two_articles(self):
        admin = User.objects.create_superuser("staff", password="local-test-only")
        self.client.force_login(admin)
        for n in range(2):
            response = self.client.post("/admin/blogs/blogpost/add/",
                {**self.data, "title": f"后台测试 {n}", "_save": "保存"})
            self.assertEqual(response.status_code, 302)
        self.assertEqual(admin.posts.count(), 2)
        self.assertContains(self.client.get("/"), "后台测试 1")
