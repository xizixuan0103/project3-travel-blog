from django.db import migrations


def initial_profile(apps, schema_editor):
    Profile = apps.get_model("blogs", "Profile")
    Profile.objects.using(schema_editor.connection.alias).get_or_create(
        pk=1, defaults={"name": "Xi Zixuan", "bio": "一个平平无奇的户外运动爱好者"}
    )


class Migration(migrations.Migration):
    dependencies = [("blogs", "0001_initial")]
    operations = [migrations.RunPython(initial_profile, migrations.RunPython.noop)]
