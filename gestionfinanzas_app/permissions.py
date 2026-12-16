from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import render
from rest_framework.permissions import DjangoModelPermissions


class StrictDjangoModelPermissions(DjangoModelPermissions):
    """
    Exige permisos nativos de Django (view, add, change, delete) para todas las
    operaciones de la API REST, incluyendo consultas GET.
    """

    perms_map = {
        'GET': ['%(app_label)s.view_%(model_name)s'],
        'OPTIONS': ['%(app_label)s.view_%(model_name)s'],
        'HEAD': ['%(app_label)s.view_%(model_name)s'],
        'POST': ['%(app_label)s.add_%(model_name)s'],
        'PUT': ['%(app_label)s.change_%(model_name)s'],
        'PATCH': ['%(app_label)s.change_%(model_name)s'],
        'DELETE': ['%(app_label)s.delete_%(model_name)s'],
    }


class PermisoCRUDMixin(LoginRequiredMixin, PermissionRequiredMixin):
    """
    Combina autenticación obligatoria (LoginRequiredMixin) y autorización basada
    en permisos CRUD (PermissionRequiredMixin).
    - Usuario anónimo: redirige al login (HTTP 302).
    - Usuario autenticado sin permiso: responde HTTP 403 Forbidden con plantilla 403.html.
    """

    permission_denied_message = (
        'No cuentas con los permisos necesarios para realizar esta operación.'
    )

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            permisos = self.get_permission_required()
            grupos = list(self.request.user.groups.values_list('name', flat=True))
            contexto = {
                'mensaje_error': self.get_permission_denied_message(),
                'permisos_requeridos': permisos,
                'grupos_usuario': grupos,
            }
            return render(self.request, '403.html', contexto, status=403)
        return super().handle_no_permission()
