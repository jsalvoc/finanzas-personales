from datetime import date
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from . import models as mod


class FinanzasCRUDTestCase(TestCase):
    def setUp(self):
        self.auth_user = User.objects.create_user(
            username='tester',
            email='tester@finanzascentral.cl',
            password='ClavePrueba2026!',
        )
        self.perfil = mod.PerfilAcceso.objects.create(
            codigo='PERF-TEST',
            nombre='Perfil Prueba',
            nivel_permiso='ESTANDAR',
            descripcion='Perfil de prueba',
        )
        self.tipo_cuenta = mod.TipoCuenta.objects.create(
            codigo='CTA-TEST',
            nombre='Cuenta Prueba',
            descripcion='Tipo de cuenta de prueba',
        )
        self.usuario = mod.Usuario.objects.create(
            nombre='Ana Pérez',
            rut='18.111.222-3',
            correo='ana@ejemplo.cl',
            telefono='+56911112222',
            perfil=self.perfil,
        )
        self.categoria = mod.Categoria.objects.create(
            nombre='Servicios',
            tipo='GASTO',
            descripcion='Gastos básicos',
            es_privada=False,
        )
        self.cuenta = mod.Cuenta.objects.create(
            nombre='Cuenta Principal',
            institucion='Banco Prueba',
            usuario=self.usuario,
            tipo_cuenta=self.tipo_cuenta,
            saldo_inicial=500000,
            saldo_actual=450000,
            es_privada=True,
        )
        self.presupuesto = mod.Presupuesto.objects.create(
            nombre='Presupuesto Mensual',
            usuario=self.usuario,
            categoria=self.categoria,
            monto_limite=200000,
            monto_ejecutado=50000,
            fecha_inicio=date(2026, 11, 1),
            fecha_fin=date(2026, 11, 30),
            estado='ACTIVO',
        )
        self.transaccion = mod.Transaccion.objects.create(
            cuenta=self.cuenta,
            categoria=self.categoria,
            tipo_movimiento='GASTO',
            monto=50000,
            fecha=date(2026, 11, 10),
            descripcion='Pago luz',
            estado='COMPLETADA',
            es_excepcional=False,
        )
        self.auditoria = mod.HistorialAuditoria.objects.create(
            transaccion=self.transaccion,
            usuario_responsable=self.usuario,
            estado_anterior='PENDIENTE',
            estado_nuevo='COMPLETADA',
            motivo='Confirmación bancaria',
        )
        self.indicador = mod.IndicadorGestion.objects.create(
            usuario=self.usuario,
            periodo='2026-11',
            total_ingresos=900000,
            total_gastos=300000,
            porcentaje_uso_presupuesto=55.50,
            tendencia='POSITIVA',
        )

    def test_vista_publica_y_inicio(self):
        for nombre in ('index', 'inicio'):
            resp = self.client.get(reverse(nombre))
            self.assertEqual(resp.status_code, 200)
            self.assertContains(resp, 'FinanzasCentral')

    def test_listados_y_detalles_todas_entidades(self):
        self.client.force_login(self.auth_user)
        rutas = [
            ('listado_perfiles', 'detalle_perfil', self.perfil.pk),
            ('listado_tipos_cuenta', 'detalle_tipo_cuenta', self.tipo_cuenta.pk),
            ('listado_usuarios', 'detalle_usuario', self.usuario.pk),
            ('listado_categorias', 'detalle_categoria', self.categoria.pk),
            ('listado_cuentas', 'detalle_cuenta', self.cuenta.pk),
            ('listado_presupuestos', 'detalle_presupuesto', self.presupuesto.pk),
            ('listado_transacciones', 'detalle_transaccion', self.transaccion.pk),
            ('listado_auditorias', 'detalle_auditoria', self.auditoria.pk),
            ('listado_indicadores', 'detalle_indicador', self.indicador.pk),
        ]
        for lista_url, detalle_url, pk in rutas:
            self.assertEqual(self.client.get(reverse(lista_url)).status_code, 200)
            self.assertEqual(self.client.get(reverse(detalle_url, args=[pk])).status_code, 200)

    def test_api_rest_acumulativa(self):
        self.assertEqual(self.client.get('/gestionfinanzas_app/transacciones/').status_code, 403)
        self.client.force_login(self.auth_user)
        endpoints = [
            '/gestionfinanzas_app/',
            '/gestionfinanzas_app/perfiles-acceso/',
            '/gestionfinanzas_app/tipos-cuenta/',
            '/gestionfinanzas_app/usuarios/',
            '/gestionfinanzas_app/categorias/',
            '/gestionfinanzas_app/cuentas/',
            '/gestionfinanzas_app/presupuestos/',
            '/gestionfinanzas_app/transacciones/',
            '/gestionfinanzas_app/historial-auditoria/',
            '/gestionfinanzas_app/indicadores-gestion/',
        ]
        for url in endpoints:
            self.assertEqual(self.client.get(url).status_code, 200)
