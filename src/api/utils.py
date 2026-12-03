import logging

from django.conf import settings
from djgentelella.permission_management import AllPermission, AllPermissionByAction
from rest_framework.generics import get_object_or_404

from auth_and_perms.organization_utils import user_is_allowed_on_organization
from laboratory.models import OrganizationStructure

logger = logging.getLogger("organilab")


class PermissionBase:
    """Exige pertenecer a la organización de la petición.

    Va **delante** del permiso de djgentelella: ``BasePermission.has_permission`` no
    llama a ``super()``, así que detrás no se ejecutaría nunca.

    La organización sale de la URL (``url_kwarg``, por defecto ``lookup_keyword``) y, si
    no está ahí, de ``as_param_method`` cuando se indica; si no, del cuerpo y por último
    de la cabecera, para que esta no pueda contradecir lo que usa la vista.
    """

    lookup_keyword = "org_pk"
    as_param_method = None
    url_kwarg = None

    def get_organization_pk(self, request, view):
        url_kwarg = self.url_kwarg or self.lookup_keyword
        if url_kwarg in view.kwargs:
            return view.kwargs[url_kwarg]
        if self.as_param_method is not None:
            return getattr(request, self.as_param_method.upper()).get(
                self.lookup_keyword
            )
        if hasattr(request.data, "get") and self.lookup_keyword in request.data:
            return request.data.get(self.lookup_keyword)
        return request.headers.get(self.lookup_keyword)

    def has_permission(self, request, view):
        organization = self.get_organization_pk(request, view)
        if organization is None:
            return False
        try:
            organization = get_object_or_404(
                OrganizationStructure.objects.using(settings.READONLY_DATABASE),
                pk=organization,
            )
            user_is_allowed_on_organization(request.user, organization)
        except Exception as e:
            logger.warning("User not allowed to organization", exc_info=e)
            return False
        return super().has_permission(request, view)


class AllPermissionOrganization(PermissionBase, AllPermission):
    def __init__(
        self, perms, lookup_keyword="org_pk", as_param_method=None, url_kwarg=None
    ):
        self.lookup_keyword = lookup_keyword
        self.as_param_method = as_param_method
        self.url_kwarg = url_kwarg

        super().__init__(perms)

    def __call__(self, *args, **kwargs):
        return self


class AllPermissionOrganizationByAction(PermissionBase, AllPermissionByAction):

    def __init__(self, lookup_keyword="org_pk"):
        self.lookup_keyword = lookup_keyword
        super().__init__()

    def __call__(self, *args, **kwargs):
        return self
