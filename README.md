# 山野之间 · Beyond the Peaks

Project 3 个人旅行博客。首页显示 Xi Zixuan 的公开简介与按发布时间倒序排列的所有日记。每篇日记保存实际发布账号，地点和旅行日期可选。文章初始为空，演示内容由你添加。

## Windows 启动

将压缩包完整解压到可写目录，例如 D 盘的 TravelBlog。安装 Python 3.12 至 3.14（含 pip，勾选加入 PATH）。双击 `start.cmd`。首次启动会联网在项目内创建独立环境、安装依赖并迁移数据库。按提示创建管理员，邮箱可以留空，输入密码时屏幕不显示字符。程序打开 <http://127.0.0.1:8764/>。保留黑色窗口，按 Ctrl+C 停止。下次再双击即可。

若双击无法启动，在含 manage.py 的文件夹打开 PowerShell，逐行执行以下命令。已有管理员时跳过 createsuperuser。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8764
```

macOS / Linux 可用 python3 创建环境，将后续命令中的解释器换成 .venv/bin/python。若 8764 端口已占用，手动启动时改用 8765 并访问相应端口。忘记密码可运行 `python manage.py changepassword 用户名`，应使用项目环境中的 Python。

## 第一次填写内容

1. 进入 [管理后台](http://127.0.0.1:8764/admin/)，登录管理员，在「旅行日记」中点击「增加」。请按作业要求亲自在这里录入两篇短文并分别保存。标题、分类和正文必填，分类可自行输入。作者由服务器绑定为当前账号。
2. 返回首页检查两篇文章的标题、日期和全文。管理后台和普通网站共用登录状态。登录后点「我的文章」可以进入首页资料与背景，改显示名、简介、头像和封面。默认雪山照片保留在 static/snow.jpg，网页用 CSS 调整方向。清除自选首页背景时恢复默认照片。
3. 「写日记」用于普通作者新增文章。「我的文章」可编辑或二次确认后删除本人的文章。文章正文以空行分段，正文照片可逐张添加，选择插在第几段后。填 0 则放在文末。编辑时勾选照片下的删除框并保存即可移除该照片。相册自动汇总公开日记封面与正文照片。
4. 文章、资料、图片均可被访客浏览。发布前请自行移除照片中不希望公开的位置等信息。原图存储上限为每张 15 MB，格式为 JPG、PNG、WebP。删文会删除数据库关联，磁盘文件仍需单独管理。修改或删除本地文件前先备份。
5. 初始包无用户密码、测试文章或个人数据库。请保留同一目录中的 db.sqlite3、media/ 和 .secret，备份时一起复制。更新代码时不要用空数据库覆盖它们。

## 按课件验收

| 身份 | 操作 | 预期 |
| --- | --- | --- |
| 访客 | 使用未登录窗口打开首页、详情 | 公开阅读，日期由新到旧 |
| 访客 | 访问 /posts/new/ 或已有文章的编辑地址 | 先跳转到登录页 |
| 普通作者 A | 点击登录页的注册入口，注册新账号并发布文章 | 总数加一，作者是 A |
| 普通作者 A | 在详情页点编辑，记下编辑地址并修改标题 | 刷新仍为新标题，文章编号、发布时间和总数不变 |
| 普通作者 B | 在另一个浏览器会话注册，阅读 A 的文章并访问刚才的编辑地址 | 允许阅读，修改请求返回 403，文章保持不变 |
| 作者 A | 重新打开原文，再重启服务核对 | 仍保留 A 的修改 |

截图时保留公开首页和日期列表、作者保存前后、另一账号被拒绝的画面。正式提交请用自己的文章重新截图。管理员、A 和 B 用三个不同账号，演示后可由本人删除测试日记。

## 代码说明

- Blog/settings.py 与 Blog/urls.py 管理本机设置、登录和路由。
- blogs/models.py 中 BlogPost 通过 owner 关联用户，Photo 通过 post 关联文章，Profile 单独保存站长资料。
- blogs/views.py 中 write 复用表单处理逻辑。新建传入绑定登录用户的新对象，编辑先调用 owned_post 校验作者，再绑定已有对象。照片与日记在一个数据库事务中保存。
- blogs/forms.py 仅允许填写内容字段，封面和正文图片经 Django ImageField 校验。模板默认转义正文，不执行读者输入的 HTML。
- blogs/tests.py 在独立测试库及临时媒体目录中验证公开阅读、权限、新增与修改、图片插入、筛选、注册和后台录入等。
- templates/、static/ 包含页面、样式、交互和站长提供的默认照片。界面无需外部字体或 CDN。

## 提交及资料来源

此配置供本机课程演示，默认开启调试，不要直接暴露到公网。提交 GitHub 前确认自己有权分享照片及简介，建议用私有仓库并给教师与助教开放读取权限。只上传源码、迁移、依赖清单、静态资源与说明，排除数据库、个人上传、密钥和虚拟环境。提交时将可访问的仓库链接与版本号写进 PDF。

作业依据为课程《项目三 Web 开发个人博客作业要求》。雪山照片、首页名字和简介由站长提供。开发使用 Django 5.2、SQLite、Pillow。报告参考 [深圳大学实验报告模板](https://github.com/ChaoFan996/Experiment-Report-Template-SZU)。

## 本次提交

版本 v1.0.0。实验报告位于 [report/Project3-Report.pdf](report/Project3-Report.pdf)，包含站长实际填写的四篇日记截图、作者保存修改和另一账号被拒绝修改的证据。报告的网页源码是 report/report.html。
