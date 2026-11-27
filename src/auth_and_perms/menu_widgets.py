"""Widgets de menú de auth_and_perms, declarados ante djgentelella.

djgentelella solo dibuja los widgets de menú que el proyecto declara; este
módulo (``<app>/menu_widgets.py``) se descubre solo. El ``MenuItem`` que dibuja
el botón de terminar la suplantación lo creó ``0014_impostorwidget`` y lo
renombró ``0036_impostor_menu_widget``::

    MenuItem.objects.create(
        key=IMPOSTOR_MENU_WIDGET, title='', category='sidebarfooter',
        url_name=IMPOSTOR_MENU_WIDGET, is_widget=True,
        icon='fa fa-user-secret', only_icon=True)
"""

from django.urls import reverse
from django.utils.html import format_html
from django.utils.translation import gettext as _

from djgentelella.menu import register_menu_widget

__all__ = ["IMPOSTOR_MENU_WIDGET", "ImpostorWidget"]

#: El ``url_name`` (y la ``key``) del item del pie de la barra lateral.
IMPOSTOR_MENU_WIDGET = "auth_and_perms-impostor"


@register_menu_widget(name=IMPOSTOR_MENU_WIDGET)
class ImpostorWidget:
    """Botón del pie de la barra lateral que termina la suplantación.

    Solo aparece mientras el usuario suplanta a otro: ``ImpostorMiddleware``
    deja entonces ``request.impostor_info``.
    """

    def __init__(self, context):
        self.context = context

    def render(self):
        return ""

    def render_js(self):
        return ""

    def render_external_html(self):
        return ""

    def get_menu_item(self):
        request = self.context["context"].get("request")
        if not hasattr(request, "impostor_info"):
            return ""
        item = self.context["item"]
        return format_html(
            '<a id="fsb_{}" title="{}" aria-controls="divref" aria-expanded="false" class="bg-red" href="{}">'
            '<span class="{}" aria-hidden="true"></span></a>',
            item.id,
            _("Switch user"),
            reverse("auth_and_perms:remove_impostor"),
            item.icon or "",
        )
