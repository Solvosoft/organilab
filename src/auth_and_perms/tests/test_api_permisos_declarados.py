"""Lookups sin sesión y viewsets que declaraban `perms` sin aplicarlos."""

from django.test import SimpleTestCase
from django.urls import reverse
from djgentelella.permission_management import AllPermissionByAction

from auth_and_perms.api.viewsets import UserListViewset
from auth_and_perms.models import Rol
from auth_and_perms.tests.escenario import EscenarioOrganizaciones
from laboratory.api import views as lab_views
from laboratory.models import EquipmentType, Object, UserOrganization
from report.api.views import RegencyViewSet

LOOKUPS = (
    "userbase", "groupbase", "rolsearch", "objectsearch",
    "prudencesearch", "dangersearch", "imagebasename",
)
VIEWSETS = (
    UserListViewset, RegencyViewSet,
    lab_views.InstrumentalFamilyManagementViewset,
    lab_views.EquipmentTypeManagementViewset,
    lab_views.ReactiveManagementViewset,
    lab_views.LaboratoryProcessViewset,
    lab_views.ShelfObjectHcodeViewset,
    lab_views.ShelObjectReactiveViewset,
)


class PermisosDeclaradosTest(SimpleTestCase):
    def test_los_viewsets_aplican_sus_perms(self):
        for viewset in VIEWSETS:
            with self.subTest(viewset=viewset.__name__):
                self.assertIn(AllPermissionByAction, viewset.permission_classes)


class LookupsTest(EscenarioOrganizaciones):
    def textos(self, nombre, **params):
        response = self.client.get(reverse(nombre + "-list"), params)
        self.assertEqual(response.status_code, 200, response.content[:300])
        return [fila["text"] for fila in response.json()["results"]]

    def test_sin_sesion_se_niegan(self):
        for nombre in LOOKUPS:
            with self.subTest(lookup=nombre):
                response = self.client.get(reverse(nombre + "-list"), headers={"accept": "application/json"})
                self.assertIn(response.status_code, (401, 403))

    def test_con_sesion_responden(self):
        self.client.force_login(self.crear_usuario("miembro", self.org_a))
        for nombre in LOOKUPS:
            with self.subTest(lookup=nombre):
                self.assertEqual(self.client.get(reverse(nombre + "-list")).status_code, 200)

    def test_usuarios_solo_de_la_institucion(self):
        # Miembro de la hija: ve a los de la raíz, no a los de otra institución.
        self.crear_usuario("zz-raiz", self.org_a)
        self.crear_usuario("zz-ajeno", self.org_b)
        inactivo = self.crear_usuario("zz-inactivo", self.org_a)
        UserOrganization.objects.filter(user=inactivo).update(status=False)
        self.client.force_login(self.crear_usuario("zz-hija", self.org_a_hija))
        self.assertCountEqual(self.textos("userbase", term="zz-"), ["zz-raiz", "zz-hija"])

    def test_usuario_sin_organizacion_solo_se_ve_a_si_mismo(self):
        self.crear_usuario("zz-otro", self.org_a)
        self.client.force_login(self.crear_usuario("zz-solo"))
        self.assertEqual(self.textos("userbase", term="zz-"), ["zz-solo"])

    def test_superusuario_ve_todos(self):
        self.crear_usuario("zz-a", self.org_a)
        self.crear_usuario("zz-b", self.org_b)
        self.client.force_login(self.crear_usuario("raiz", is_superuser=True))
        self.assertCountEqual(self.textos("userbase", term="zz-"), ["zz-a", "zz-b"])

    def test_roles_de_otra_institucion_no_se_listan(self):
        for org in (self.org_a, self.org_b):
            org.rol.add(Rol.objects.create(name="zz %s" % org.name))
        self.client.force_login(self.crear_usuario("miembro", self.org_a))
        self.assertEqual(self.textos("rolsearch", term="zz"), ["zz Organización A"])

    def test_objetos_acotados_y_privados_solo_de_lo_propio(self):
        for nombre, org, publico in (
            ("propio", self.org_a_hija, False), ("raiz-publico", self.org_a, True),
            ("raiz-privado", self.org_a, False), ("ajeno", self.org_b, True),
        ):
            Object.objects.create(
                code="zz", name=nombre, type=Object.REACTIVE, organization=org, is_public=publico
            )
        self.client.force_login(self.crear_usuario("hija", self.org_a_hija))
        textos = self.textos("objectsearch", term="zz")
        self.assertEqual(len(textos), 2)
        self.assertTrue(any("propio" in t for t in textos))
        self.assertTrue(any("raiz-publico" in t for t in textos))


class ViewsetsTest(EscenarioOrganizaciones):
    def url(self, nombre, *args):
        return reverse("laboratory:" + nombre, args=[self.org_a.pk, self.lab_a.pk, *args])

    def test_sin_permiso_se_niega_y_no_cambia_nada(self):
        tipo = EquipmentType.objects.create(name="zz", description="zz")
        self.client.force_login(
            self.crear_usuario("lector", self.org_a, perms=["laboratory.view_object"])
        )
        self.assertNegado(self.client.delete(self.url("api-equipmenttype-detail", tipo.pk)))
        self.assertTrue(EquipmentType.objects.filter(pk=tipo.pk).exists())
        self.assertNegado(self.client.post(self.url("api-equipmenttype-list"), {"name": "a"}))
        for nombre in ("api-instrumentalfamily", "api-laboratory-process",
                       "api-shelfobject-hcode", "api-shelobjectsreactives"):
            with self.subTest(api=nombre):
                self.assertNegado(self.client.get(self.url(nombre + "-list")))
        self.assertNegado(self.client.post(self.url("api-reactive-list"), {"name": "a"}))
        self.assertNegado(self.client.get(reverse("report:api-regency-list", args=[self.org_a.pk])))
        self.assertNegado(self.client.get(reverse("auth_and_perms:api-userlist-list")))

    def test_con_permiso_de_lectura_se_lista(self):
        # `view_object` es lo que piden las páginas de tipos de equipo y de reactivos.
        self.client.force_login(
            self.crear_usuario("lector", self.org_a, perms=["laboratory.view_object"])
        )
        for nombre in ("api-equipmenttype", "api-reactive"):
            with self.subTest(api=nombre):
                self.assertEqual(self.client.get(self.url(nombre + "-list")).status_code, 200)

    def test_con_permisos_se_lista(self):
        self.client.force_login(self.crear_usuario("gestor", self.org_a, perms=[
            "laboratory.view_catalog", "laboratory.view_laboratoryprocess", "laboratory.view_shelfobject",
        ]))
        for nombre in ("api-instrumentalfamily", "api-laboratory-process",
                       "api-shelfobject-hcode", "api-shelobjectsreactives"):
            with self.subTest(api=nombre):
                self.assertEqual(self.client.get(self.url(nombre + "-list")).status_code, 200)
