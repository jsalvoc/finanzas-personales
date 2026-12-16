from datetime import datetime

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Sum
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from rest_framework import viewsets
from rest_framework.authentication import BasicAuthentication, SessionAuthentication

from . import forms
from . import models as mod
from . import serializer as ser
from .permissions import PermisoCRUDMixin, StrictDjangoModelPermissions


def _obtener_contexto_financiero(user=None):
    saldo_total = (
        mod.Cuenta.objects.filter(habilitado=True).aggregate(total=Sum('saldo_actual'))['total'] or 0
    )
    total_ingresos = (
        mod.Transaccion.objects.filter(habilitado=True, tipo_movimiento='INGRESO', estado='COMPLETADA')
        .aggregate(total=Sum('monto'))['total']
        or 0
    )
    total_gastos = (
        mod.Transaccion.objects.filter(habilitado=True, tipo_movimiento='GASTO', estado='COMPLETADA')
        .aggregate(total=Sum('monto'))['total']
        or 0
    )
    movimientos_recientes = (
        mod.Transaccion.objects.select_related('cuenta', 'categoria')
        .order_by('-fecha', '-id')[:6]
    )

    definicion_modulos = [
        {
            'titulo': 'Transacciones',
            'descripcion': 'Ingresos, gastos, transferencias y control de excepciones.',
            'cantidad': mod.Transaccion.objects.count(),
            'url_lista': 'listado_transacciones',
            'url_crear': 'crear_transaccion',
            'grupo': 'Operaciones',
            'modelo': 'transaccion',
        },
        {
            'titulo': 'Cuentas Financieras',
            'descripcion': 'Control de saldos iniciales, actuales e instituciones.',
            'cantidad': mod.Cuenta.objects.count(),
            'url_lista': 'listado_cuentas',
            'url_crear': 'crear_cuenta',
            'grupo': 'Operaciones',
            'modelo': 'cuenta',
        },
        {
            'titulo': 'Presupuestos',
            'descripcion': 'Límites de gasto por categoría, período y ejecución.',
            'cantidad': mod.Presupuesto.objects.count(),
            'url_lista': 'listado_presupuestos',
            'url_crear': 'crear_presupuesto',
            'grupo': 'Operaciones',
            'modelo': 'presupuesto',
        },
        {
            'titulo': 'Categorías',
            'descripcion': 'Clasificación de ingresos, gastos, ahorros y privacidad.',
            'cantidad': mod.Categoria.objects.count(),
            'url_lista': 'listado_categorias',
            'url_crear': 'crear_categoria',
            'grupo': 'Catálogos',
            'modelo': 'categoria',
        },
        {
            'titulo': 'Tipos de Cuenta',
            'descripcion': 'Catálogo de cuentas corrientes, vista, ahorro y efectivo.',
            'cantidad': mod.TipoCuenta.objects.count(),
            'url_lista': 'listado_tipos_cuenta',
            'url_crear': 'crear_tipo_cuenta',
            'grupo': 'Catálogos',
            'modelo': 'tipocuenta',
        },
        {
            'titulo': 'Usuarios',
            'descripcion': 'Titulares y actores que operan diariamente en la plataforma.',
            'cantidad': mod.Usuario.objects.count(),
            'url_lista': 'listado_usuarios',
            'url_crear': 'crear_usuario',
            'grupo': 'Seguridad',
            'modelo': 'usuario',
        },
        {
            'titulo': 'Perfiles de Acceso',
            'descripcion': 'Roles y niveles de permiso definidos en el sistema.',
            'cantidad': mod.PerfilAcceso.objects.count(),
            'url_lista': 'listado_perfiles',
            'url_crear': 'crear_perfil',
            'grupo': 'Seguridad',
            'modelo': 'perfilacceso',
        },
        {
            'titulo': 'Historial de Auditoría',
            'descripcion': 'Trazabilidad histórica de cambios de estado en transacciones.',
            'cantidad': mod.HistorialAuditoria.objects.count(),
            'url_lista': 'listado_auditorias',
            'url_crear': 'crear_auditoria',
            'grupo': 'Control',
            'modelo': 'historialauditoria',
        },
        {
            'titulo': 'Indicadores de Gestión',
            'descripcion': 'Resumen mensual de ingresos, gastos, uso presupuestario y tendencia.',
            'cantidad': mod.IndicadorGestion.objects.count(),
            'url_lista': 'listado_indicadores',
            'url_crear': 'crear_indicador',
            'grupo': 'Control',
            'modelo': 'indicadorgestion',
        },
    ]

    resumen_modulos = []
    for modulo in definicion_modulos:
        modelo = modulo['modelo']
        puede_ver = user.has_perm(f'gestionfinanzas_app.view_{modelo}') if user else True
        puede_crear = user.has_perm(f'gestionfinanzas_app.add_{modelo}') if user else True
        if puede_ver:
            modulo['puede_ver'] = puede_ver
            modulo['puede_crear'] = puede_crear
            resumen_modulos.append(modulo)

    return {
        'plataforma': 'FinanzasCentral',
        'saldo_total': saldo_total,
        'total_ingresos': total_ingresos,
        'total_gastos': total_gastos,
        'balance_neto': total_ingresos - total_gastos,
        'total_transacciones': mod.Transaccion.objects.count(),
        'total_cuentas': mod.Cuenta.objects.filter(habilitado=True).count(),
        'total_presupuestos': mod.Presupuesto.objects.filter(habilitado=True).count(),
        'total_usuarios': mod.Usuario.objects.filter(habilitado=True).count(),
        'movimientos': movimientos_recientes,
        'resumen_modulos': resumen_modulos,
    }


# ==============================================================================
# Vistas basadas en función (FBV) - Portada pública, Dashboard, Registro, 403 y 404
# ==============================================================================
def index(request):
    if request.user.is_authenticated:
        contexto = _obtener_contexto_financiero(request.user)
    else:
        contexto = {'plataforma': 'FinanzasCentral'}
    return render(request, 'index.html', contexto)


@login_required
def dashboard(request):
    request.session['ultima_visita_panel'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    request.session['usuario_sesion'] = request.user.username
    request.session['visitas_panel'] = request.session.get('visitas_panel', 0) + 1

    contexto = _obtener_contexto_financiero(request.user)
    contexto['presupuestos_recientes'] = (
        mod.Presupuesto.objects.select_related('usuario', 'categoria').order_by('-id')[:4]
    )
    contexto['indicadores_recientes'] = (
        mod.IndicadorGestion.objects.select_related('usuario').order_by('-periodo', '-id')[:4]
    )
    contexto['grupos_usuario'] = list(request.user.groups.values_list('name', flat=True))
    contexto['visitas_panel'] = request.session['visitas_panel']
    contexto['ultima_visita_panel'] = request.session['ultima_visita_panel']
    return render(request, 'dashboard.html', contexto)


def registro(request):
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == 'POST':
        form = forms.RegistroUsuarioForm(request.POST)
        if form.is_valid():
            user = form.save()
            grupo_estandar = Group.objects.filter(name='Usuario Estandar').first()
            if grupo_estandar:
                user.groups.add(grupo_estandar)
            login(request, user)
            messages.success(
                request,
                f'¡Bienvenido a FinanzasCentral, {user.username}! Tu cuenta fue creada correctamente.',
            )
            return redirect('index')
        messages.error(
            request,
            'No fue posible completar el registro. Revisa los errores indicados en el formulario.',
        )
    else:
        form = forms.RegistroUsuarioForm()
    return render(request, 'registration/registro.html', {'form': form})


def error_403(request, exception=None):
    grupos = (
        list(request.user.groups.values_list('name', flat=True))
        if request.user.is_authenticated
        else []
    )
    contexto = {
        'mensaje_error': 'No cuentas con los permisos necesarios para acceder a este recurso.',
        'grupos_usuario': grupos,
    }
    return render(request, '403.html', contexto, status=403)


def error_404(request, exception):
    contexto = {
        'mensaje_error': 'El registro o ruta financiera que buscas no existe en nuestros sistemas.'
    }
    return render(request, '404.html', contexto, status=404)


# ==============================================================================
# Mixins auxiliares
# ==============================================================================
class DeleteSuccessMessageMixin:
    success_message = 'Registro eliminado correctamente.'

    def form_valid(self, form):
        messages.success(self.request, self.success_message)
        return super().form_valid(form)


class ProtectedModelViewSet(viewsets.ModelViewSet):
    """ViewSet base protegido con autenticación de sesión/básica y permisos CRUD de Django."""

    authentication_classes = [SessionAuthentication, BasicAuthentication]
    permission_classes = [StrictDjangoModelPermissions]


# ==============================================================================
# API REST (DRF) - ModelViewSet protegidos para CRUD REST completo
# ==============================================================================
class PerfilAccesoViewSet(ProtectedModelViewSet):
    """Gestión de perfiles de acceso y niveles de permiso definidos en la plataforma."""

    queryset = mod.PerfilAcceso.objects.all()
    serializer_class = ser.PerfilAccesoSerializer


class TipoCuentaViewSet(ProtectedModelViewSet):
    """Catálogo de tipos de cuentas financieras (Corriente, Vista, Ahorro, Efectivo)."""

    queryset = mod.TipoCuenta.objects.all()
    serializer_class = ser.TipoCuentaSerializer


class UsuarioViewSet(ProtectedModelViewSet):
    """Administración de usuarios financieros titulares de cuentas y presupuestos."""

    queryset = mod.Usuario.objects.all()
    serializer_class = ser.UsuarioSerializer


class CategoriaViewSet(ProtectedModelViewSet):
    """Clasificación de movimientos y presupuestos según tipo (Ingreso, Gasto, Ahorro)."""

    queryset = mod.Categoria.objects.all()
    serializer_class = ser.CategoriaSerializer


class CuentaViewSet(ProtectedModelViewSet):
    """Gestión de cuentas bancarias y billeteras con control de saldo inicial y actual."""

    queryset = mod.Cuenta.objects.all()
    serializer_class = ser.CuentaSerializer


class PresupuestoViewSet(ProtectedModelViewSet):
    """Planificación y seguimiento de presupuestos por usuario, categoría y período."""

    queryset = mod.Presupuesto.objects.all()
    serializer_class = ser.PresupuestoSerializer


class TransaccionViewSet(ProtectedModelViewSet):
    """Registro y consulta de movimientos financieros (ingresos, gastos y transferencias)."""

    queryset = mod.Transaccion.objects.all()
    serializer_class = ser.TransaccionSerializer


class HistorialAuditoriaViewSet(ProtectedModelViewSet):
    """Trazabilidad histórica de cambios de estado registrados sobre las transacciones."""

    queryset = mod.HistorialAuditoria.objects.all()
    serializer_class = ser.HistorialAuditoriaSerializer


class IndicadorGestionViewSet(ProtectedModelViewSet):
    """Indicadores periódicos de ingresos, gastos, uso presupuestario y tendencia financiera."""

    queryset = mod.IndicadorGestion.objects.all()
    serializer_class = ser.IndicadorGestionSerializer


# ==============================================================================
# CRUD Web con CBV nativas de Django
# Protegidas con LoginRequiredMixin + PermissionRequiredMixin (vía PermisoCRUDMixin)
# 1. PerfilAcceso
# ==============================================================================
class PerfilAccesoListView(PermisoCRUDMixin, ListView):
    model = mod.PerfilAcceso
    permission_required = 'gestionfinanzas_app.view_perfilacceso'
    template_name = 'gestionfinanzas_app/perfil_acceso/listado_perfiles.html'
    ordering = ['-id']


class PerfilAccesoDetailView(PermisoCRUDMixin, DetailView):
    model = mod.PerfilAcceso
    permission_required = 'gestionfinanzas_app.view_perfilacceso'
    template_name = 'gestionfinanzas_app/perfil_acceso/detalle_perfil.html'


class PerfilAccesoCreateView(PermisoCRUDMixin, SuccessMessageMixin, CreateView):
    model = mod.PerfilAcceso
    permission_required = 'gestionfinanzas_app.add_perfilacceso'
    form_class = forms.PerfilAccesoForm
    template_name = 'gestionfinanzas_app/perfil_acceso/formulario_perfil.html'
    success_url = reverse_lazy('listado_perfiles')
    success_message = 'Perfil de acceso registrado correctamente.'
    extra_context = {'titulo_formulario': 'Nuevo Perfil de Acceso', 'texto_boton': 'Guardar Perfil'}


class PerfilAccesoUpdateView(PermisoCRUDMixin, SuccessMessageMixin, UpdateView):
    model = mod.PerfilAcceso
    permission_required = 'gestionfinanzas_app.change_perfilacceso'
    form_class = forms.PerfilAccesoForm
    template_name = 'gestionfinanzas_app/perfil_acceso/formulario_perfil.html'
    success_url = reverse_lazy('listado_perfiles')
    success_message = 'Perfil de acceso actualizado correctamente.'
    extra_context = {'titulo_formulario': 'Editar Perfil de Acceso', 'texto_boton': 'Guardar Cambios'}


class PerfilAccesoDeshabilitarView(PermisoCRUDMixin, SuccessMessageMixin, UpdateView):
    model = mod.PerfilAcceso
    permission_required = 'gestionfinanzas_app.change_perfilacceso'
    form_class = forms.DeshabilitarPerfilAccesoForm
    template_name = 'gestionfinanzas_app/comunes/deshabilitar_registro.html'
    success_url = reverse_lazy('listado_perfiles')
    success_message = 'Estado de habilitación del perfil actualizado correctamente.'
    extra_context = {'entidad_nombre': 'Perfil de Acceso', 'url_volver': 'listado_perfiles'}


class PerfilAccesoDeleteView(PermisoCRUDMixin, DeleteSuccessMessageMixin, DeleteView):
    model = mod.PerfilAcceso
    permission_required = 'gestionfinanzas_app.delete_perfilacceso'
    template_name = 'gestionfinanzas_app/perfil_acceso/eliminar_perfil.html'
    success_url = reverse_lazy('listado_perfiles')
    success_message = 'Perfil de acceso eliminado definitivamente.'


# ==============================================================================
# 2. TipoCuenta
# ==============================================================================
class TipoCuentaListView(PermisoCRUDMixin, ListView):
    model = mod.TipoCuenta
    permission_required = 'gestionfinanzas_app.view_tipocuenta'
    template_name = 'gestionfinanzas_app/tipo_cuenta/listado_tipos_cuenta.html'
    ordering = ['-id']


class TipoCuentaDetailView(PermisoCRUDMixin, DetailView):
    model = mod.TipoCuenta
    permission_required = 'gestionfinanzas_app.view_tipocuenta'
    template_name = 'gestionfinanzas_app/tipo_cuenta/detalle_tipo_cuenta.html'


class TipoCuentaCreateView(PermisoCRUDMixin, SuccessMessageMixin, CreateView):
    model = mod.TipoCuenta
    permission_required = 'gestionfinanzas_app.add_tipocuenta'
    form_class = forms.TipoCuentaForm
    template_name = 'gestionfinanzas_app/tipo_cuenta/formulario_tipo_cuenta.html'
    success_url = reverse_lazy('listado_tipos_cuenta')
    success_message = 'Tipo de cuenta registrado correctamente.'
    extra_context = {'titulo_formulario': 'Nuevo Tipo de Cuenta', 'texto_boton': 'Guardar Tipo de Cuenta'}


class TipoCuentaUpdateView(PermisoCRUDMixin, SuccessMessageMixin, UpdateView):
    model = mod.TipoCuenta
    permission_required = 'gestionfinanzas_app.change_tipocuenta'
    form_class = forms.TipoCuentaForm
    template_name = 'gestionfinanzas_app/tipo_cuenta/formulario_tipo_cuenta.html'
    success_url = reverse_lazy('listado_tipos_cuenta')
    success_message = 'Tipo de cuenta actualizado correctamente.'
    extra_context = {'titulo_formulario': 'Editar Tipo de Cuenta', 'texto_boton': 'Guardar Cambios'}


class TipoCuentaDeshabilitarView(PermisoCRUDMixin, SuccessMessageMixin, UpdateView):
    model = mod.TipoCuenta
    permission_required = 'gestionfinanzas_app.change_tipocuenta'
    form_class = forms.DeshabilitarTipoCuentaForm
    template_name = 'gestionfinanzas_app/comunes/deshabilitar_registro.html'
    success_url = reverse_lazy('listado_tipos_cuenta')
    success_message = 'Estado de habilitación del tipo de cuenta actualizado.'
    extra_context = {'entidad_nombre': 'Tipo de Cuenta', 'url_volver': 'listado_tipos_cuenta'}


class TipoCuentaDeleteView(PermisoCRUDMixin, DeleteSuccessMessageMixin, DeleteView):
    model = mod.TipoCuenta
    permission_required = 'gestionfinanzas_app.delete_tipocuenta'
    template_name = 'gestionfinanzas_app/tipo_cuenta/eliminar_tipo_cuenta.html'
    success_url = reverse_lazy('listado_tipos_cuenta')
    success_message = 'Tipo de cuenta eliminado definitivamente.'


# ==============================================================================
# 3. Usuario
# ==============================================================================
class UsuarioListView(PermisoCRUDMixin, ListView):
    model = mod.Usuario
    permission_required = 'gestionfinanzas_app.view_usuario'
    template_name = 'gestionfinanzas_app/usuario/listado_usuarios.html'

    def get_queryset(self):
        return mod.Usuario.objects.select_related('perfil').order_by('-id')


class UsuarioDetailView(PermisoCRUDMixin, DetailView):
    model = mod.Usuario
    permission_required = 'gestionfinanzas_app.view_usuario'
    template_name = 'gestionfinanzas_app/usuario/detalle_usuario.html'

    def get_queryset(self):
        return mod.Usuario.objects.select_related('perfil')


class UsuarioCreateView(PermisoCRUDMixin, SuccessMessageMixin, CreateView):
    model = mod.Usuario
    permission_required = 'gestionfinanzas_app.add_usuario'
    form_class = forms.UsuarioForm
    template_name = 'gestionfinanzas_app/usuario/formulario_usuario.html'
    success_url = reverse_lazy('listado_usuarios')
    success_message = 'Usuario registrado correctamente.'
    extra_context = {'titulo_formulario': 'Nuevo Usuario', 'texto_boton': 'Guardar Usuario'}


class UsuarioUpdateView(PermisoCRUDMixin, SuccessMessageMixin, UpdateView):
    model = mod.Usuario
    permission_required = 'gestionfinanzas_app.change_usuario'
    form_class = forms.UsuarioForm
    template_name = 'gestionfinanzas_app/usuario/formulario_usuario.html'
    success_url = reverse_lazy('listado_usuarios')
    success_message = 'Usuario actualizado correctamente.'
    extra_context = {'titulo_formulario': 'Editar Usuario', 'texto_boton': 'Guardar Cambios'}


class UsuarioDeshabilitarView(PermisoCRUDMixin, SuccessMessageMixin, UpdateView):
    model = mod.Usuario
    permission_required = 'gestionfinanzas_app.change_usuario'
    form_class = forms.DeshabilitarUsuarioForm
    template_name = 'gestionfinanzas_app/comunes/deshabilitar_registro.html'
    success_url = reverse_lazy('listado_usuarios')
    success_message = 'Estado de habilitación del usuario actualizado.'
    extra_context = {'entidad_nombre': 'Usuario', 'url_volver': 'listado_usuarios'}


class UsuarioDeleteView(PermisoCRUDMixin, DeleteSuccessMessageMixin, DeleteView):
    model = mod.Usuario
    permission_required = 'gestionfinanzas_app.delete_usuario'
    template_name = 'gestionfinanzas_app/usuario/eliminar_usuario.html'
    success_url = reverse_lazy('listado_usuarios')
    success_message = 'Usuario eliminado definitivamente.'


# ==============================================================================
# 4. Categoria
# ==============================================================================
class CategoriaListView(PermisoCRUDMixin, ListView):
    model = mod.Categoria
    permission_required = 'gestionfinanzas_app.view_categoria'
    template_name = 'gestionfinanzas_app/categoria/listado_categorias.html'
    ordering = ['-id']


class CategoriaDetailView(PermisoCRUDMixin, DetailView):
    model = mod.Categoria
    permission_required = 'gestionfinanzas_app.view_categoria'
    template_name = 'gestionfinanzas_app/categoria/detalle_categoria.html'


class CategoriaCreateView(PermisoCRUDMixin, SuccessMessageMixin, CreateView):
    model = mod.Categoria
    permission_required = 'gestionfinanzas_app.add_categoria'
    form_class = forms.CategoriaForm
    template_name = 'gestionfinanzas_app/categoria/formulario_categoria.html'
    success_url = reverse_lazy('listado_categorias')
    success_message = 'Categoría registrada correctamente.'
    extra_context = {'titulo_formulario': 'Nueva Categoría', 'texto_boton': 'Guardar Categoría'}


class CategoriaUpdateView(PermisoCRUDMixin, SuccessMessageMixin, UpdateView):
    model = mod.Categoria
    permission_required = 'gestionfinanzas_app.change_categoria'
    form_class = forms.CategoriaForm
    template_name = 'gestionfinanzas_app/categoria/formulario_categoria.html'
    success_url = reverse_lazy('listado_categorias')
    success_message = 'Categoría actualizada correctamente.'
    extra_context = {'titulo_formulario': 'Editar Categoría', 'texto_boton': 'Guardar Cambios'}


class CategoriaDeshabilitarView(PermisoCRUDMixin, SuccessMessageMixin, UpdateView):
    model = mod.Categoria
    permission_required = 'gestionfinanzas_app.change_categoria'
    form_class = forms.DeshabilitarCategoriaForm
    template_name = 'gestionfinanzas_app/comunes/deshabilitar_registro.html'
    success_url = reverse_lazy('listado_categorias')
    success_message = 'Estado de habilitación de la categoría actualizado.'
    extra_context = {'entidad_nombre': 'Categoría', 'url_volver': 'listado_categorias'}


class CategoriaDeleteView(PermisoCRUDMixin, DeleteSuccessMessageMixin, DeleteView):
    model = mod.Categoria
    permission_required = 'gestionfinanzas_app.delete_categoria'
    template_name = 'gestionfinanzas_app/categoria/eliminar_categoria.html'
    success_url = reverse_lazy('listado_categorias')
    success_message = 'Categoría eliminada definitivamente.'


# ==============================================================================
# 5. Cuenta
# ==============================================================================
class CuentaListView(PermisoCRUDMixin, ListView):
    model = mod.Cuenta
    permission_required = 'gestionfinanzas_app.view_cuenta'
    template_name = 'gestionfinanzas_app/cuenta/listado_cuentas.html'

    def get_queryset(self):
        return mod.Cuenta.objects.select_related('usuario', 'tipo_cuenta').order_by('-id')


class CuentaDetailView(PermisoCRUDMixin, DetailView):
    model = mod.Cuenta
    permission_required = 'gestionfinanzas_app.view_cuenta'
    template_name = 'gestionfinanzas_app/cuenta/detalle_cuenta.html'

    def get_queryset(self):
        return mod.Cuenta.objects.select_related('usuario', 'tipo_cuenta')


class CuentaCreateView(PermisoCRUDMixin, SuccessMessageMixin, CreateView):
    model = mod.Cuenta
    permission_required = 'gestionfinanzas_app.add_cuenta'
    form_class = forms.CuentaForm
    template_name = 'gestionfinanzas_app/cuenta/formulario_cuenta.html'
    success_url = reverse_lazy('listado_cuentas')
    success_message = 'Cuenta financiera registrada correctamente.'
    extra_context = {'titulo_formulario': 'Nueva Cuenta Financiera', 'texto_boton': 'Guardar Cuenta'}


class CuentaUpdateView(PermisoCRUDMixin, SuccessMessageMixin, UpdateView):
    model = mod.Cuenta
    permission_required = 'gestionfinanzas_app.change_cuenta'
    form_class = forms.CuentaForm
    template_name = 'gestionfinanzas_app/cuenta/formulario_cuenta.html'
    success_url = reverse_lazy('listado_cuentas')
    success_message = 'Cuenta financiera actualizada correctamente.'
    extra_context = {'titulo_formulario': 'Editar Cuenta Financiera', 'texto_boton': 'Guardar Cambios'}


class CuentaDeshabilitarView(PermisoCRUDMixin, SuccessMessageMixin, UpdateView):
    model = mod.Cuenta
    permission_required = 'gestionfinanzas_app.change_cuenta'
    form_class = forms.DeshabilitarCuentaForm
    template_name = 'gestionfinanzas_app/comunes/deshabilitar_registro.html'
    success_url = reverse_lazy('listado_cuentas')
    success_message = 'Estado de habilitación de la cuenta actualizado.'
    extra_context = {'entidad_nombre': 'Cuenta Financiera', 'url_volver': 'listado_cuentas'}


class CuentaDeleteView(PermisoCRUDMixin, DeleteSuccessMessageMixin, DeleteView):
    model = mod.Cuenta
    permission_required = 'gestionfinanzas_app.delete_cuenta'
    template_name = 'gestionfinanzas_app/cuenta/eliminar_cuenta.html'
    success_url = reverse_lazy('listado_cuentas')
    success_message = 'Cuenta financiera eliminada definitivamente.'


# ==============================================================================
# 6. Presupuesto
# ==============================================================================
class PresupuestoListView(PermisoCRUDMixin, ListView):
    model = mod.Presupuesto
    permission_required = 'gestionfinanzas_app.view_presupuesto'
    template_name = 'gestionfinanzas_app/presupuesto/listado_presupuestos.html'

    def get_queryset(self):
        return mod.Presupuesto.objects.select_related('usuario', 'categoria').order_by('-id')


class PresupuestoDetailView(PermisoCRUDMixin, DetailView):
    model = mod.Presupuesto
    permission_required = 'gestionfinanzas_app.view_presupuesto'
    template_name = 'gestionfinanzas_app/presupuesto/detalle_presupuesto.html'

    def get_queryset(self):
        return mod.Presupuesto.objects.select_related('usuario', 'categoria')


class PresupuestoCreateView(PermisoCRUDMixin, SuccessMessageMixin, CreateView):
    model = mod.Presupuesto
    permission_required = 'gestionfinanzas_app.add_presupuesto'
    form_class = forms.PresupuestoForm
    template_name = 'gestionfinanzas_app/presupuesto/formulario_presupuesto.html'
    success_url = reverse_lazy('listado_presupuestos')
    success_message = 'Presupuesto registrado correctamente.'
    extra_context = {'titulo_formulario': 'Nuevo Presupuesto', 'texto_boton': 'Guardar Presupuesto'}


class PresupuestoUpdateView(PermisoCRUDMixin, SuccessMessageMixin, UpdateView):
    model = mod.Presupuesto
    permission_required = 'gestionfinanzas_app.change_presupuesto'
    form_class = forms.PresupuestoForm
    template_name = 'gestionfinanzas_app/presupuesto/formulario_presupuesto.html'
    success_url = reverse_lazy('listado_presupuestos')
    success_message = 'Presupuesto actualizado correctamente.'
    extra_context = {'titulo_formulario': 'Editar Presupuesto', 'texto_boton': 'Guardar Cambios'}


class PresupuestoDeshabilitarView(PermisoCRUDMixin, SuccessMessageMixin, UpdateView):
    model = mod.Presupuesto
    permission_required = 'gestionfinanzas_app.change_presupuesto'
    form_class = forms.DeshabilitarPresupuestoForm
    template_name = 'gestionfinanzas_app/comunes/deshabilitar_registro.html'
    success_url = reverse_lazy('listado_presupuestos')
    success_message = 'Estado de habilitación del presupuesto actualizado.'
    extra_context = {'entidad_nombre': 'Presupuesto', 'url_volver': 'listado_presupuestos'}


class PresupuestoDeleteView(PermisoCRUDMixin, DeleteSuccessMessageMixin, DeleteView):
    model = mod.Presupuesto
    permission_required = 'gestionfinanzas_app.delete_presupuesto'
    template_name = 'gestionfinanzas_app/presupuesto/eliminar_presupuesto.html'
    success_url = reverse_lazy('listado_presupuestos')
    success_message = 'Presupuesto eliminado definitivamente.'


# ==============================================================================
# 7. Transaccion
# ==============================================================================
class TransaccionListView(PermisoCRUDMixin, ListView):
    model = mod.Transaccion
    permission_required = 'gestionfinanzas_app.view_transaccion'
    template_name = 'gestionfinanzas_app/transaccion/listado_transacciones.html'

    def get_queryset(self):
        return mod.Transaccion.objects.select_related('cuenta', 'cuenta__usuario', 'categoria').order_by('-fecha', '-id')


class TransaccionDetailView(PermisoCRUDMixin, DetailView):
    model = mod.Transaccion
    permission_required = 'gestionfinanzas_app.view_transaccion'
    template_name = 'gestionfinanzas_app/transaccion/detalle_transaccion.html'

    def get_queryset(self):
        return mod.Transaccion.objects.select_related('cuenta', 'cuenta__usuario', 'categoria')


class TransaccionCreateView(PermisoCRUDMixin, SuccessMessageMixin, CreateView):
    model = mod.Transaccion
    permission_required = 'gestionfinanzas_app.add_transaccion'
    form_class = forms.TransaccionForm
    template_name = 'gestionfinanzas_app/transaccion/formulario_transaccion.html'
    success_url = reverse_lazy('listado_transacciones')
    success_message = 'Transacción registrada correctamente.'
    extra_context = {'titulo_formulario': 'Nueva Transacción', 'texto_boton': 'Guardar Transacción'}


class TransaccionUpdateView(PermisoCRUDMixin, SuccessMessageMixin, UpdateView):
    model = mod.Transaccion
    permission_required = 'gestionfinanzas_app.change_transaccion'
    form_class = forms.TransaccionForm
    template_name = 'gestionfinanzas_app/transaccion/formulario_transaccion.html'
    success_url = reverse_lazy('listado_transacciones')
    success_message = 'Transacción actualizada correctamente.'
    extra_context = {'titulo_formulario': 'Editar Transacción', 'texto_boton': 'Guardar Cambios'}


class TransaccionDeshabilitarView(PermisoCRUDMixin, SuccessMessageMixin, UpdateView):
    model = mod.Transaccion
    permission_required = 'gestionfinanzas_app.change_transaccion'
    form_class = forms.DeshabilitarTransaccionForm
    template_name = 'gestionfinanzas_app/comunes/deshabilitar_registro.html'
    success_url = reverse_lazy('listado_transacciones')
    success_message = 'Estado de habilitación de la transacción actualizado.'
    extra_context = {'entidad_nombre': 'Transacción', 'url_volver': 'listado_transacciones'}


class TransaccionDeleteView(PermisoCRUDMixin, DeleteSuccessMessageMixin, DeleteView):
    model = mod.Transaccion
    permission_required = 'gestionfinanzas_app.delete_transaccion'
    template_name = 'gestionfinanzas_app/transaccion/eliminar_transaccion.html'
    success_url = reverse_lazy('listado_transacciones')
    success_message = 'Transacción eliminada definitivamente.'


# ==============================================================================
# 8. HistorialAuditoria
# ==============================================================================
class HistorialAuditoriaListView(PermisoCRUDMixin, ListView):
    model = mod.HistorialAuditoria
    permission_required = 'gestionfinanzas_app.view_historialauditoria'
    template_name = 'gestionfinanzas_app/historial_auditoria/listado_auditorias.html'

    def get_queryset(self):
        return mod.HistorialAuditoria.objects.select_related('transaccion', 'usuario_responsable').order_by('-fecha_cambio', '-id')


class HistorialAuditoriaDetailView(PermisoCRUDMixin, DetailView):
    model = mod.HistorialAuditoria
    permission_required = 'gestionfinanzas_app.view_historialauditoria'
    template_name = 'gestionfinanzas_app/historial_auditoria/detalle_auditoria.html'

    def get_queryset(self):
        return mod.HistorialAuditoria.objects.select_related('transaccion', 'usuario_responsable')


class HistorialAuditoriaCreateView(PermisoCRUDMixin, SuccessMessageMixin, CreateView):
    model = mod.HistorialAuditoria
    permission_required = 'gestionfinanzas_app.add_historialauditoria'
    form_class = forms.HistorialAuditoriaForm
    template_name = 'gestionfinanzas_app/historial_auditoria/formulario_auditoria.html'
    success_url = reverse_lazy('listado_auditorias')
    success_message = 'Registro de auditoría creado correctamente.'
    extra_context = {'titulo_formulario': 'Nuevo Registro de Auditoría', 'texto_boton': 'Guardar Auditoría'}


class HistorialAuditoriaUpdateView(PermisoCRUDMixin, SuccessMessageMixin, UpdateView):
    model = mod.HistorialAuditoria
    permission_required = 'gestionfinanzas_app.change_historialauditoria'
    form_class = forms.HistorialAuditoriaForm
    template_name = 'gestionfinanzas_app/historial_auditoria/formulario_auditoria.html'
    success_url = reverse_lazy('listado_auditorias')
    success_message = 'Registro de auditoría actualizado correctamente.'
    extra_context = {'titulo_formulario': 'Editar Registro de Auditoría', 'texto_boton': 'Guardar Cambios'}


class HistorialAuditoriaDeshabilitarView(PermisoCRUDMixin, SuccessMessageMixin, UpdateView):
    model = mod.HistorialAuditoria
    permission_required = 'gestionfinanzas_app.change_historialauditoria'
    form_class = forms.DeshabilitarHistorialAuditoriaForm
    template_name = 'gestionfinanzas_app/comunes/deshabilitar_registro.html'
    success_url = reverse_lazy('listado_auditorias')
    success_message = 'Estado de habilitación del registro de auditoría actualizado.'
    extra_context = {'entidad_nombre': 'Registro de Auditoría', 'url_volver': 'listado_auditorias'}


class HistorialAuditoriaDeleteView(PermisoCRUDMixin, DeleteSuccessMessageMixin, DeleteView):
    model = mod.HistorialAuditoria
    permission_required = 'gestionfinanzas_app.delete_historialauditoria'
    template_name = 'gestionfinanzas_app/historial_auditoria/eliminar_auditoria.html'
    success_url = reverse_lazy('listado_auditorias')
    success_message = 'Registro de auditoría eliminado definitivamente.'


# ==============================================================================
# 9. IndicadorGestion
# ==============================================================================
class IndicadorGestionListView(PermisoCRUDMixin, ListView):
    model = mod.IndicadorGestion
    permission_required = 'gestionfinanzas_app.view_indicadorgestion'
    template_name = 'gestionfinanzas_app/indicador_gestion/listado_indicadores.html'

    def get_queryset(self):
        return mod.IndicadorGestion.objects.select_related('usuario').order_by('-periodo', '-id')


class IndicadorGestionDetailView(PermisoCRUDMixin, DetailView):
    model = mod.IndicadorGestion
    permission_required = 'gestionfinanzas_app.view_indicadorgestion'
    template_name = 'gestionfinanzas_app/indicador_gestion/detalle_indicador.html'

    def get_queryset(self):
        return mod.IndicadorGestion.objects.select_related('usuario')


class IndicadorGestionCreateView(PermisoCRUDMixin, SuccessMessageMixin, CreateView):
    model = mod.IndicadorGestion
    permission_required = 'gestionfinanzas_app.add_indicadorgestion'
    form_class = forms.IndicadorGestionForm
    template_name = 'gestionfinanzas_app/indicador_gestion/formulario_indicador.html'
    success_url = reverse_lazy('listado_indicadores')
    success_message = 'Indicador de gestión registrado correctamente.'
    extra_context = {'titulo_formulario': 'Nuevo Indicador de Gestión', 'texto_boton': 'Guardar Indicador'}


class IndicadorGestionUpdateView(PermisoCRUDMixin, SuccessMessageMixin, UpdateView):
    model = mod.IndicadorGestion
    permission_required = 'gestionfinanzas_app.change_indicadorgestion'
    form_class = forms.IndicadorGestionForm
    template_name = 'gestionfinanzas_app/indicador_gestion/formulario_indicador.html'
    success_url = reverse_lazy('listado_indicadores')
    success_message = 'Indicador de gestión actualizado correctamente.'
    extra_context = {'titulo_formulario': 'Editar Indicador de Gestión', 'texto_boton': 'Guardar Cambios'}


class IndicadorGestionDeshabilitarView(PermisoCRUDMixin, SuccessMessageMixin, UpdateView):
    model = mod.IndicadorGestion
    permission_required = 'gestionfinanzas_app.change_indicadorgestion'
    form_class = forms.DeshabilitarIndicadorGestionForm
    template_name = 'gestionfinanzas_app/comunes/deshabilitar_registro.html'
    success_url = reverse_lazy('listado_indicadores')
    success_message = 'Estado de habilitación del indicador actualizado.'
    extra_context = {'entidad_nombre': 'Indicador de Gestión', 'url_volver': 'listado_indicadores'}


class IndicadorGestionDeleteView(PermisoCRUDMixin, DeleteSuccessMessageMixin, DeleteView):
    model = mod.IndicadorGestion
    permission_required = 'gestionfinanzas_app.delete_indicadorgestion'
    template_name = 'gestionfinanzas_app/indicador_gestion/eliminar_indicador.html'
    success_url = reverse_lazy('listado_indicadores')
    success_message = 'Indicador de gestión eliminado definitivamente.'
