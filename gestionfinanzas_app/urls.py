from django.urls import path, include
from rest_framework import routers
from gestionfinanzas_app import views

# Enrutador REST Framework (API REST acumulativa)
enrutador = routers.DefaultRouter()

enrutador.register(r'perfiles-acceso', views.PerfilAccesoViewSet)
enrutador.register(r'tipos-cuenta', views.TipoCuentaViewSet)
enrutador.register(r'usuarios', views.UsuarioViewSet)
enrutador.register(r'categorias', views.CategoriaViewSet)
enrutador.register(r'cuentas', views.CuentaViewSet)
enrutador.register(r'presupuestos', views.PresupuestoViewSet)
enrutador.register(r'transacciones', views.TransaccionViewSet)
enrutador.register(r'historial-auditoria', views.HistorialAuditoriaViewSet)
enrutador.register(r'indicadores-gestion', views.IndicadorGestionViewSet)

urlpatterns = [
    # API REST (DRF)
    path('', include(enrutador.urls)),

    # 1. CRUD CBV - Perfiles de Acceso
    path('grupo_perfil/listado_perfiles/', views.PerfilAccesoListView.as_view(), name='listado_perfiles'),
    path('grupo_perfil/crear_perfil/', views.PerfilAccesoCreateView.as_view(), name='crear_perfil'),
    path('grupo_perfil/<int:pk>/detalle_perfil/', views.PerfilAccesoDetailView.as_view(), name='detalle_perfil'),
    path('grupo_perfil/<int:pk>/modificar_perfil/', views.PerfilAccesoUpdateView.as_view(), name='modificar_perfil'),
    path('grupo_perfil/<int:pk>/deshabilitar_perfil/', views.PerfilAccesoDeshabilitarView.as_view(), name='deshabilitar_perfil'),
    path('grupo_perfil/<int:pk>/eliminar_perfil/', views.PerfilAccesoDeleteView.as_view(), name='eliminar_perfil'),

    # 2. CRUD CBV - Tipos de Cuenta
    path('grupo_tipo_cuenta/listado_tipos_cuenta/', views.TipoCuentaListView.as_view(), name='listado_tipos_cuenta'),
    path('grupo_tipo_cuenta/crear_tipo_cuenta/', views.TipoCuentaCreateView.as_view(), name='crear_tipo_cuenta'),
    path('grupo_tipo_cuenta/<int:pk>/detalle_tipo_cuenta/', views.TipoCuentaDetailView.as_view(), name='detalle_tipo_cuenta'),
    path('grupo_tipo_cuenta/<int:pk>/modificar_tipo_cuenta/', views.TipoCuentaUpdateView.as_view(), name='modificar_tipo_cuenta'),
    path('grupo_tipo_cuenta/<int:pk>/deshabilitar_tipo_cuenta/', views.TipoCuentaDeshabilitarView.as_view(), name='deshabilitar_tipo_cuenta'),
    path('grupo_tipo_cuenta/<int:pk>/eliminar_tipo_cuenta/', views.TipoCuentaDeleteView.as_view(), name='eliminar_tipo_cuenta'),

    # 3. CRUD CBV - Usuarios
    path('grupo_usuario/listado_usuarios/', views.UsuarioListView.as_view(), name='listado_usuarios'),
    path('grupo_usuario/crear_usuario/', views.UsuarioCreateView.as_view(), name='crear_usuario'),
    path('grupo_usuario/<int:pk>/detalle_usuario/', views.UsuarioDetailView.as_view(), name='detalle_usuario'),
    path('grupo_usuario/<int:pk>/modificar_usuario/', views.UsuarioUpdateView.as_view(), name='modificar_usuario'),
    path('grupo_usuario/<int:pk>/deshabilitar_usuario/', views.UsuarioDeshabilitarView.as_view(), name='deshabilitar_usuario'),
    path('grupo_usuario/<int:pk>/eliminar_usuario/', views.UsuarioDeleteView.as_view(), name='eliminar_usuario'),

    # 4. CRUD CBV - Categorías
    path('grupo_categoria/listado_categorias/', views.CategoriaListView.as_view(), name='listado_categorias'),
    path('grupo_categoria/crear_categoria/', views.CategoriaCreateView.as_view(), name='crear_categoria'),
    path('grupo_categoria/<int:pk>/detalle_categoria/', views.CategoriaDetailView.as_view(), name='detalle_categoria'),
    path('grupo_categoria/<int:pk>/modificar_categoria/', views.CategoriaUpdateView.as_view(), name='modificar_categoria'),
    path('grupo_categoria/<int:pk>/deshabilitar_categoria/', views.CategoriaDeshabilitarView.as_view(), name='deshabilitar_categoria'),
    path('grupo_categoria/<int:pk>/eliminar_categoria/', views.CategoriaDeleteView.as_view(), name='eliminar_categoria'),

    # 5. CRUD CBV - Cuentas Financieras
    path('grupo_cuenta/listado_cuentas/', views.CuentaListView.as_view(), name='listado_cuentas'),
    path('grupo_cuenta/crear_cuenta/', views.CuentaCreateView.as_view(), name='crear_cuenta'),
    path('grupo_cuenta/<int:pk>/detalle_cuenta/', views.CuentaDetailView.as_view(), name='detalle_cuenta'),
    path('grupo_cuenta/<int:pk>/modificar_cuenta/', views.CuentaUpdateView.as_view(), name='modificar_cuenta'),
    path('grupo_cuenta/<int:pk>/deshabilitar_cuenta/', views.CuentaDeshabilitarView.as_view(), name='deshabilitar_cuenta'),
    path('grupo_cuenta/<int:pk>/eliminar_cuenta/', views.CuentaDeleteView.as_view(), name='eliminar_cuenta'),

    # 6. CRUD CBV - Presupuestos
    path('grupo_presupuesto/listado_presupuestos/', views.PresupuestoListView.as_view(), name='listado_presupuestos'),
    path('grupo_presupuesto/crear_presupuesto/', views.PresupuestoCreateView.as_view(), name='crear_presupuesto'),
    path('grupo_presupuesto/<int:pk>/detalle_presupuesto/', views.PresupuestoDetailView.as_view(), name='detalle_presupuesto'),
    path('grupo_presupuesto/<int:pk>/modificar_presupuesto/', views.PresupuestoUpdateView.as_view(), name='modificar_presupuesto'),
    path('grupo_presupuesto/<int:pk>/deshabilitar_presupuesto/', views.PresupuestoDeshabilitarView.as_view(), name='deshabilitar_presupuesto'),
    path('grupo_presupuesto/<int:pk>/eliminar_presupuesto/', views.PresupuestoDeleteView.as_view(), name='eliminar_presupuesto'),

    # 7. CRUD CBV - Transacciones
    path('grupo_transaccion/listado_transacciones/', views.TransaccionListView.as_view(), name='listado_transacciones'),
    path('grupo_transaccion/crear_transaccion/', views.TransaccionCreateView.as_view(), name='crear_transaccion'),
    path('grupo_transaccion/<int:pk>/detalle_transaccion/', views.TransaccionDetailView.as_view(), name='detalle_transaccion'),
    path('grupo_transaccion/<int:pk>/modificar_transaccion/', views.TransaccionUpdateView.as_view(), name='modificar_transaccion'),
    path('grupo_transaccion/<int:pk>/deshabilitar_transaccion/', views.TransaccionDeshabilitarView.as_view(), name='deshabilitar_transaccion'),
    path('grupo_transaccion/<int:pk>/eliminar_transaccion/', views.TransaccionDeleteView.as_view(), name='eliminar_transaccion'),

    # 8. CRUD CBV - Historial de Auditoría
    path('grupo_auditoria/listado_auditorias/', views.HistorialAuditoriaListView.as_view(), name='listado_auditorias'),
    path('grupo_auditoria/crear_auditoria/', views.HistorialAuditoriaCreateView.as_view(), name='crear_auditoria'),
    path('grupo_auditoria/<int:pk>/detalle_auditoria/', views.HistorialAuditoriaDetailView.as_view(), name='detalle_auditoria'),
    path('grupo_auditoria/<int:pk>/modificar_auditoria/', views.HistorialAuditoriaUpdateView.as_view(), name='modificar_auditoria'),
    path('grupo_auditoria/<int:pk>/deshabilitar_auditoria/', views.HistorialAuditoriaDeshabilitarView.as_view(), name='deshabilitar_auditoria'),
    path('grupo_auditoria/<int:pk>/eliminar_auditoria/', views.HistorialAuditoriaDeleteView.as_view(), name='eliminar_auditoria'),

    # 9. CRUD CBV - Indicadores de Gestión
    path('grupo_indicador/listado_indicadores/', views.IndicadorGestionListView.as_view(), name='listado_indicadores'),
    path('grupo_indicador/crear_indicador/', views.IndicadorGestionCreateView.as_view(), name='crear_indicador'),
    path('grupo_indicador/<int:pk>/detalle_indicador/', views.IndicadorGestionDetailView.as_view(), name='detalle_indicador'),
    path('grupo_indicador/<int:pk>/modificar_indicador/', views.IndicadorGestionUpdateView.as_view(), name='modificar_indicador'),
    path('grupo_indicador/<int:pk>/deshabilitar_indicador/', views.IndicadorGestionDeshabilitarView.as_view(), name='deshabilitar_indicador'),
    path('grupo_indicador/<int:pk>/eliminar_indicador/', views.IndicadorGestionDeleteView.as_view(), name='eliminar_indicador'),
]
