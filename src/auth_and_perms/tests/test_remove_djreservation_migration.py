"""La migración que quita djreservation solo borra sus tablas si están vacías."""

import contextlib
import importlib
import io

from django.apps import apps
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.db import connection
from django.test import TestCase

from auth_and_perms.models import Rol

migration = importlib.import_module("auth_and_perms.migrations.0037_remove_djreservation")


class RemoveDjreservationTest(TestCase):

    def run_drop(self):
        # atomic=False: la prueba ya está en una transacción y aquí no hay DDL diferido.
        with connection.schema_editor(atomic=False) as editor:
            migration.drop_empty_tables(apps, editor)

    def create_tables(self):
        with connection.cursor() as cursor:
            cursor.execute("CREATE TABLE djreservation_reservation (id bigint PRIMARY KEY)")
            for name in ("product", "observation", "reservationtoken"):
                cursor.execute(
                    "CREATE TABLE djreservation_%s (id bigint PRIMARY KEY, "
                    "reservation_id bigint REFERENCES djreservation_reservation (id))" % name
                )
            cursor.execute(
                "INSERT INTO django_migrations (app, name, applied) VALUES ('djreservation', '0001_initial', now())"
            )

    def remaining(self):
        with connection.cursor() as cursor:
            tables = set(connection.introspection.table_names(cursor)) & set(migration.TABLES)
            cursor.execute("SELECT count(*) FROM django_migrations WHERE app = 'djreservation'")
            return len(tables), cursor.fetchone()[0]

    def test_sin_tablas_no_hace_nada(self):
        self.run_drop()
        self.assertEqual(self.remaining(), (0, 0))

    def test_tablas_vacias_se_borran(self):
        self.create_tables()
        self.run_drop()
        self.assertEqual(self.remaining(), (0, 0))

    def test_con_filas_no_se_borra_ninguna(self):
        self.create_tables()
        with connection.cursor() as cursor:
            cursor.execute("INSERT INTO djreservation_reservation VALUES (1)")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.run_drop()
        self.assertIn("djreservation_reservation tiene filas", output.getvalue())
        self.assertEqual(self.remaining(), (4, 1))

    def test_los_permisos_salen_de_los_roles(self):
        content_type = ContentType.objects.create(app_label="djreservation", model="reservation")
        old = Permission.objects.create(content_type=content_type, codename="add_reservation", name="x")
        kept = Permission.objects.get(
            content_type__app_label="reservations_management", codename="add_reservations"
        )
        rol = Rol.objects.create(name="Con reservas")
        rol.permissions.add(old, kept)
        with connection.schema_editor(atomic=False) as editor:
            migration.remove_permissions(apps, editor)
        self.assertEqual(list(rol.permissions.all()), [kept])
        self.assertTrue(ContentType.objects.filter(pk=content_type.pk).exists())
