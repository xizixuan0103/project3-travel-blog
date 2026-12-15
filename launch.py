"""Start the local coursework demo without shipping a password or a database."""
import os
import threading
import webbrowser
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Blog.settings")

import django
from django.contrib.auth import get_user_model
from django.core.management import call_command

if __name__ == "__main__":
    django.setup()
    call_command("migrate", interactive=False, verbosity=0)
    if not get_user_model().objects.filter(is_superuser=True, is_active=True).exists():
        print("首次使用，请创建博客管理员。邮箱可留空，输入密码时屏幕不会显示字符。")
        call_command("createsuperuser")
    address = "127.0.0.1:8764"
    print(f"访问 http://{address}/，关闭此窗口即可停止本地网站。")
    threading.Timer(2, webbrowser.open, args=(f"http://{address}/",)).start()
    call_command("runserver", address, use_reloader=False)
