from django.db import migrations

OLD_URL_NAME = "auth_and_perms.djgentelellaimportorwidget.ImpostorWidget"
# auth_and_perms.menu_widgets.IMPOSTOR_MENU_WIDGET, copiado: una migración no
# importa código que puede cambiar.
NEW_URL_NAME = "auth_and_perms-impostor"


def forwards(apps, schema_editor):
    """El item del widget pasa a nombrarlo por su nombre registrado y toma la
    misma key, la que usa un menú exportado e importado de nuevo."""
    MenuItem = apps.get_model("djgentelella", "MenuItem")
    for item in MenuItem.objects.filter(url_name=OLD_URL_NAME, is_widget=True):
        item.url_name = NEW_URL_NAME
        taken = MenuItem.objects.filter(key=NEW_URL_NAME, site=item.site).exclude(pk=item.pk).exists()
        if not item.key and not taken:
            item.key = NEW_URL_NAME
        item.save(update_fields=["url_name", "key"])


def backwards(apps, schema_editor):
    MenuItem = apps.get_model("djgentelella", "MenuItem")
    for item in MenuItem.objects.filter(url_name=NEW_URL_NAME, is_widget=True):
        item.url_name = OLD_URL_NAME
        if item.key == NEW_URL_NAME:
            item.key = None
        item.save(update_fields=["url_name", "key"])


class Migration(migrations.Migration):

    dependencies = [
        ("auth_and_perms", "0035_alter_profile_language"),
        ("djgentelella", "0024_menuitem_key"),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
