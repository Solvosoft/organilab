"""Las vistas con ``AllPermissionOrganization*`` niegan la organización ajena."""

from django.core import checks
from django.test import SimpleTestCase
from django.urls import reverse
from djgentelella.permission_management import AllPermission, AllPermissionByAction

from api.utils import (
    AllPermissionOrganization,
    AllPermissionOrganizationByAction,
    PermissionBase,
)
from auth_and_perms.tests.escenario import EscenarioOrganizaciones

RIESGO = (
    "risk_management.view_regent",
    "risk_management.view_buildings",
    "risk_management.view_structure",
)


class OrdenDeHerenciaTest(SimpleTestCase):
    def test_la_organizacion_se_comprueba_antes_que_el_permiso(self):
        for clase, permiso in (
            (AllPermissionOrganization, AllPermission),
            (AllPermissionOrganizationByAction, AllPermissionByAction),
        ):
            with self.subTest(clase=clase.__name__):
                mro = clase.__mro__
                self.assertLess(mro.index(PermissionBase), mro.index(permiso))

    def test_los_perms_declarados_se_aplican(self):
        """W001/W002 de djgentelella >= 0.9.0; antes no existen y no hay avisos."""
        avisos = [
            str(aviso)
            for aviso in checks.run_checks(tags=[checks.Tags.urls])
            if aviso.id in ("djgentelella.W001", "djgentelella.W002")
        ]
        self.assertEqual(avisos, [])


class OrganizacionAjenaTest(EscenarioOrganizaciones):
    def estado(self, nombre, *args, query=None, **kwargs):
        return self.client.get(
            reverse(nombre, args=args or None, kwargs=kwargs or None), query or {}
        ).status_code

    def test_riesgo(self):
        self.client.force_login(self.crear_usuario("riesgo", self.org_a, RIESGO, ambito="perfil"))
        for base in ("api-regent", "api-building", "api-structure"):
            nombre = "riskmanagement:%s-list" % base
            with self.subTest(vista=nombre):
                self.assertEqual(self.estado(nombre, org_pk=self.org_a.pk), 200)
                self.assertEqual(self.estado(nombre, org_pk=self.org_b.pk), 403)

    def test_lookups_por_url_y_por_parametro(self):
        self.client.force_login(
            self.crear_usuario("lookups", self.org_a, ["laboratory.view_laboratory"], ambito="perfil")
        )
        for base in ("relorgbase", "relorgfullbase", "laborgbase"):
            with self.subTest(lookup=base):
                self.assertEqual(self.estado(base + "-detail", self.org_a.pk), 200)
                self.assertEqual(self.estado(base + "-detail", self.org_a_hija.pk), 200)
                self.assertEqual(self.estado(base + "-detail", self.org_b.pk), 403)
                self.assertEqual(self.estado(base + "-list", query={"organization": self.org_a.pk}), 200)
                self.assertEqual(self.estado(base + "-list", query={"organization": self.org_b.pk}), 403)
                # El parámetro propio no abre la organización ajena de la URL.
                self.assertEqual(
                    self.estado(base + "-detail", self.org_b.pk, query={"organization": self.org_a.pk}), 403
                )

    def test_la_cabecera_no_contradice_al_cuerpo(self):
        self.client.force_login(
            self.crear_usuario(
                "externos", self.org_a, ["auth_and_perms.can_add_external_user_in_org"], ambito="perfil"
            )
        )
        response = self.client.post(
            reverse("auth_and_perms:api-extuserinorg-list"),
            {"organization": self.org_b.pk},
            content_type="application/json",
            headers={"organization": str(self.org_a.pk)},
        )
        self.assertEqual(response.status_code, 403)
