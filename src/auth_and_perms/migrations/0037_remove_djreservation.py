from django.db import migrations

# De las que apuntan a las apuntadas: sin CASCADE el orden importa.
TABLES = (
    "djreservation_reservationtoken",
    "djreservation_observation",
    "djreservation_product",
    "djreservation_reservation",
)


def remove_permissions(apps, schema_editor):
    """Los permisos salen de roles, grupos y categorías. Los content types se
    quedan: la bitácora puede apuntarlos."""
    Permission = apps.get_model("auth", "Permission")
    Permission.objects.using(schema_editor.connection.alias).filter(
        content_type__app_label="djreservation"
    ).delete()


def drop_empty_tables(apps, schema_editor):
    """Solo con las cuatro vacías: si hay reservas antiguas, las tablas se quedan
    como están para decidir a mano qué hacer con ellas."""
    connection = schema_editor.connection
    quote = schema_editor.quote_name
    with connection.cursor() as cursor:
        existing = set(connection.introspection.table_names(cursor))
        tables = [table for table in TABLES if table in existing]
        if not tables:
            return
        for table in tables:
            cursor.execute("SELECT 1 FROM %s LIMIT 1" % quote(table))
            if cursor.fetchone():
                print("\n  %s tiene filas: no se borra ninguna tabla de djreservation" % table)
                return
        for table in tables:
            cursor.execute("DROP TABLE %s" % quote(table))
        cursor.execute("DELETE FROM django_migrations WHERE app = %s", ["djreservation"])


class Migration(migrations.Migration):

    dependencies = [
        ("auth_and_perms", "0036_impostor_menu_widget"),
        ("auth", "0012_alter_user_first_name_max_length"),
        ("contenttypes", "0002_remove_content_type_name"),
    ]

    operations = [
        migrations.RunPython(remove_permissions, migrations.RunPython.noop),
        migrations.RunPython(drop_empty_tables, migrations.RunPython.noop),
    ]
