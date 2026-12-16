from django.contrib import admin
from .models import (
    Categoria,
    Cuenta,
    HistorialAuditoria,
    IndicadorGestion,
    PerfilAcceso,
    Presupuesto,
    TipoCuenta,
    Transaccion,
    Usuario,
)

admin.site.site_header = 'FinanzasCentral — Administración'
admin.site.site_title = 'FinanzasCentral Admin'
admin.site.index_title = 'Panel de Administración, Grupos y Permisos'


@admin.register(PerfilAcceso)
class PerfilAccesoAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nombre', 'nivel_permiso', 'habilitado')
    list_filter = ('nivel_permiso', 'habilitado')
    search_fields = ('codigo', 'nombre')


@admin.register(TipoCuenta)
class TipoCuentaAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nombre', 'habilitado')
    list_filter = ('habilitado',)
    search_fields = ('codigo', 'nombre')


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'rut', 'correo', 'perfil', 'habilitado')
    list_filter = ('perfil', 'habilitado')
    search_fields = ('nombre', 'rut', 'correo')


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'tipo', 'es_privada', 'habilitado')
    list_filter = ('tipo', 'es_privada', 'habilitado')
    search_fields = ('nombre',)


@admin.register(Cuenta)
class CuentaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'institucion', 'usuario', 'tipo_cuenta', 'saldo_actual', 'habilitado')
    list_filter = ('tipo_cuenta', 'es_privada', 'habilitado')
    search_fields = ('nombre', 'institucion', 'usuario__nombre')


@admin.register(Presupuesto)
class PresupuestoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'usuario', 'categoria', 'monto_limite', 'monto_ejecutado', 'estado', 'habilitado')
    list_filter = ('estado', 'categoria', 'habilitado')
    search_fields = ('nombre', 'usuario__nombre')


@admin.register(Transaccion)
class TransaccionAdmin(admin.ModelAdmin):
    list_display = ('id', 'cuenta', 'categoria', 'tipo_movimiento', 'monto', 'fecha', 'estado', 'es_excepcional')
    list_filter = ('tipo_movimiento', 'estado', 'es_excepcional', 'habilitado')
    search_fields = ('descripcion', 'cuenta__nombre')


@admin.register(HistorialAuditoria)
class HistorialAuditoriaAdmin(admin.ModelAdmin):
    list_display = ('id', 'transaccion', 'usuario_responsable', 'estado_anterior', 'estado_nuevo', 'fecha_cambio')
    list_filter = ('estado_nuevo', 'habilitado')
    search_fields = ('motivo', 'usuario_responsable__nombre')


@admin.register(IndicadorGestion)
class IndicadorGestionAdmin(admin.ModelAdmin):
    list_display = ('periodo', 'usuario', 'total_ingresos', 'total_gastos', 'porcentaje_uso_presupuesto', 'tendencia')
    list_filter = ('tendencia', 'habilitado')
    search_fields = ('periodo', 'usuario__nombre')
