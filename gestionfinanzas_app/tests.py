from datetime import date
import json

from django.contrib.auth.models import Group, User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from . import forms
from . import models as mod
from .management.commands.configurar_roles import configurar_grupos_y_permisos


class FinanzasCRUDTestCase(TestCase):
    def setUp(self):
        configurar_grupos_y_permisos()

        self.admin_user = User.objects.create_user(
            username='admin_test',
            email='admin@finanzascentral.cl',
            password='ClavePrueba2026!',
        )
        self.admin_user.groups.add(Group.objects.get(name='Administrador'))

        self.operador_user = User.objects.create_user(
            username='operador_test',
            email='operador@finanzascentral.cl',
            password='ClavePrueba2026!',
        )
        self.operador_user.groups.add(Group.objects.get(name='Operador Financiero'))

        self.auditor_user = User.objects.create_user(
            username='auditor_test',
            email='auditor@finanzascentral.cl',
            password='ClavePrueba2026!',
        )
        self.auditor_user.groups.add(Group.objects.get(name='Auditor Solo Lectura'))

        self.sin_permisos_user = User.objects.create_user(
            username='sin_permisos',
            email='sinpermisos@finanzascentral.cl',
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
        # Visitante anónimo: ve portada pública sin exponer movimientos ni saldos privados
        for nombre in ('index', 'inicio'):
            resp = self.client.get(reverse(nombre))
            self.assertEqual(resp.status_code, 200)
            self.assertContains(resp, 'FinanzasCentral')
            self.assertNotContains(resp, 'Cuenta Principal')
            self.assertNotContains(resp, 'Pago luz')

        # Usuario autenticado: sí ve el resumen financiero en /
        self.client.force_login(self.admin_user)
        resp_auth = self.client.get(reverse('index'))
        self.assertEqual(resp_auth.status_code, 200)
        self.assertContains(resp_auth, 'Cuenta Principal')

    def test_registro_validacion_complejidad_password(self):
        # Contraseña débil: debe especificar exactamente qué falta
        resp_debil = self.client.post(
            reverse('registro'),
            {
                'username': 'nuevo_usuario',
                'first_name': 'Luis',
                'last_name': 'Díaz',
                'email': 'luis@finanzascentral.cl',
                'password1': 'clave',
                'password2': 'clave',
            },
        )
        self.assertEqual(resp_debil.status_code, 200)
        self.assertContains(resp_debil, 'al menos 8 caracteres')
        self.assertContains(resp_debil, 'letra mayúscula')
        self.assertContains(resp_debil, 'número')
        self.assertContains(resp_debil, 'símbolo especial')

        # Contraseña robusta: crea cuenta y asigna grupo Usuario Estandar
        resp_ok = self.client.post(
            reverse('registro'),
            {
                'username': 'nuevo_usuario',
                'first_name': 'Luis',
                'last_name': 'Díaz',
                'email': 'luis@finanzascentral.cl',
                'password1': 'Finanzas2026!',
                'password2': 'Finanzas2026!',
            },
        )
        self.assertRedirects(resp_ok, reverse('index'))
        self.assertTrue(
            User.objects.filter(username='nuevo_usuario', groups__name='Usuario Estandar').exists()
        )

    def test_login_sesiones_y_logout(self):
        resp_login = self.client.post(
            reverse('login'),
            {'username': 'admin_test', 'password': 'ClavePrueba2026!'},
        )
        self.assertRedirects(resp_login, reverse('index'))

        resp_dash = self.client.get(reverse('dashboard'))
        self.assertEqual(resp_dash.status_code, 200)
        self.assertEqual(self.client.session.get('usuario_sesion'), 'admin_test')
        self.assertGreaterEqual(self.client.session.get('visitas_panel', 0), 1)

        resp_logout = self.client.post(reverse('logout'))
        self.assertRedirects(resp_logout, reverse('index'))

        resp_protegida = self.client.get(reverse('dashboard'))
        self.assertEqual(resp_protegida.status_code, 302)
        self.assertIn(reverse('login'), resp_protegida.url)

    def test_anonimo_redirige_al_login_en_cbv(self):
        resp = self.client.get(reverse('listado_transacciones'))
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse('login'), resp.url)

    def test_listados_y_detalles_con_permisos_admin(self):
        self.client.force_login(self.admin_user)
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

    def test_restriccion_permisos_cbv_auditor_y_operador(self):
        # Auditor Solo Lectura: puede ver, pero NO crear, editar ni eliminar
        self.client.force_login(self.auditor_user)
        self.assertEqual(self.client.get(reverse('listado_transacciones')).status_code, 200)
        resp_crear = self.client.get(reverse('crear_transaccion'))
        self.assertEqual(resp_crear.status_code, 403)
        self.assertContains(resp_crear, 'Acceso Denegado', status_code=403)
        self.assertEqual(
            self.client.get(reverse('modificar_transaccion', args=[self.transaccion.pk])).status_code,
            403,
        )
        self.assertEqual(
            self.client.get(reverse('eliminar_transaccion', args=[self.transaccion.pk])).status_code,
            403,
        )

        # Operador Financiero: puede crear transacciones, pero NO eliminar ni ver Perfiles de Acceso
        self.client.force_login(self.operador_user)
        self.assertEqual(self.client.get(reverse('crear_transaccion')).status_code, 200)
        self.assertEqual(
            self.client.get(reverse('eliminar_transaccion', args=[self.transaccion.pk])).status_code,
            403,
        )
        self.assertEqual(self.client.get(reverse('listado_perfiles')).status_code, 403)

        # Usuario sin grupo ni permisos: recibe 403 en listado protegido
        self.client.force_login(self.sin_permisos_user)
        self.assertEqual(self.client.get(reverse('listado_cuentas')).status_code, 403)

    def test_api_rest_acumulativa_y_permisos(self):
        # Sin autenticar -> 403
        self.assertEqual(self.client.get('/gestionfinanzas_app/transacciones/').status_code, 403)

        # Usuario sin permisos -> 403
        self.client.force_login(self.sin_permisos_user)
        self.assertEqual(self.client.get('/gestionfinanzas_app/transacciones/').status_code, 403)

        # Auditor Solo Lectura -> GET 200, DELETE 403
        self.client.force_login(self.auditor_user)
        self.assertEqual(self.client.get('/gestionfinanzas_app/transacciones/').status_code, 200)
        self.assertEqual(
            self.client.delete(f'/gestionfinanzas_app/transacciones/{self.transaccion.pk}/').status_code,
            403,
        )

        # Administrador -> acceso completo a los 9 endpoints
        self.client.force_login(self.admin_user)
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

    def test_comando_configurar_roles(self):
        call_command('configurar_roles', verbosity=0)
        for nombre in ('Administrador', 'Operador Financiero', 'Usuario Estandar', 'Auditor Solo Lectura'):
            self.assertTrue(Group.objects.filter(name=nombre).exists())
        self.assertTrue(User.objects.filter(username='auditor_demo', groups__name='Auditor Solo Lectura').exists())
        self.assertTrue(User.objects.filter(username='operador_demo', groups__name='Operador Financiero').exists())

    def test_documentacion_swagger_redoc_y_openapi(self):
        resp_swagger = self.client.get(reverse('schema-swagger-ui'))
        self.assertEqual(resp_swagger.status_code, 200)

        resp_redoc = self.client.get(reverse('schema-redoc'))
        self.assertEqual(resp_redoc.status_code, 200)

        resp_json = self.client.get('/swagger.json')
        self.assertEqual(resp_json.status_code, 200)
        esquema = json.loads(resp_json.content.decode('utf-8'))
        self.assertEqual(esquema['info']['title'], 'FinanzasCentral API')
        self.assertEqual(esquema.get('basePath'), '/gestionfinanzas_app')
        self.assertIn('/transacciones/', esquema['paths'])

    def test_validaciones_estrictas_formularios(self):
        # Registro: nombre/apellido no aceptan números
        form_reg = forms.RegistroUsuarioForm(
            data={
                'username': 'nuevo_user2',
                'first_name': 'Juan123',
                'last_name': 'Perez99',
                'email': 'juan2@finanzascentral.cl',
                'password1': 'Finanzas.2026',
                'password2': 'Finanzas.2026',
            }
        )
        self.assertFalse(form_reg.is_valid())
        self.assertIn('first_name', form_reg.errors)
        self.assertIn('last_name', form_reg.errors)

        # Usuario: rechaza nombre con números, RUT inválido y teléfono con letras
        form_usr_bad = forms.UsuarioForm(
            data={
                'nombre': 'Carlos 123',
                'rut': '18.452.910-4',  # dígito verificador incorrecto (debe ser 6)
                'correo': 'carlos@finanzascentral.cl',
                'telefono': 'abc12345',
                'perfil': self.perfil.pk,
                'habilitado': True,
            }
        )
        self.assertFalse(form_usr_bad.is_valid())
        self.assertIn('nombre', form_usr_bad.errors)
        self.assertIn('rut', form_usr_bad.errors)
        self.assertIn('telefono', form_usr_bad.errors)

        # Usuario: RUT válido con K sin puntos se normaliza, nombre pasa a Title Case y teléfono a +56 9 XXXX XXXX
        form_usr_ok = forms.UsuarioForm(
            data={
                'nombre': 'cARLOS mUÑOZ',
                'rut': '10000013-k',
                'correo': 'Carlos@FinanzasCentral.CL',
                'telefono': '+56 9 8765 4321',
                'perfil': self.perfil.pk,
                'habilitado': True,
            }
        )
        self.assertTrue(form_usr_ok.is_valid(), form_usr_ok.errors)
        self.assertEqual(form_usr_ok.cleaned_data['nombre'], 'Carlos Muñoz')
        self.assertEqual(form_usr_ok.cleaned_data['rut'], '10.000.013-K')
        self.assertEqual(form_usr_ok.cleaned_data['correo'], 'carlos@finanzascentral.cl')
        self.assertEqual(form_usr_ok.cleaned_data['telefono'], '+56 9 8765 4321')

        # Usuario: teléfono con menos de 8 dígitos locales es rechazado
        form_tel_corto = forms.UsuarioForm(
            data={
                'nombre': 'Lucía Soto',
                'rut': '18.452.910-6',
                'correo': 'lucia@finanzascentral.cl',
                'telefono': '+56 9 1234 567',
                'perfil': self.perfil.pk,
                'habilitado': True,
            }
        )
        self.assertFalse(form_tel_corto.is_valid())
        self.assertIn('telefono', form_tel_corto.errors)

        # Presupuesto: estado ACTIVO con monto_ejecutado > monto_limite es incongruente
        form_pres = forms.PresupuestoForm(
            data={
                'nombre': 'Presupuesto Incongruente',
                'usuario': self.usuario.pk,
                'categoria': self.categoria.pk,
                'monto_limite': 100000,
                'monto_ejecutado': 150000,
                'fecha_inicio': '2026-11-01',
                'fecha_fin': '2026-11-30',
                'estado': 'ACTIVO',
                'habilitado': True,
            }
        )
        self.assertFalse(form_pres.is_valid())
        self.assertIn('estado', form_pres.errors)

        # Transacción: rechaza monto > 12 dígitos y tipo INGRESO con categoría GASTO
        form_tx = forms.TransaccionForm(
            data={
                'cuenta': self.cuenta.pk,
                'categoria': self.categoria.pk,  # tipo GASTO
                'tipo_movimiento': 'INGRESO',
                'monto': '1000000000000',
                'fecha': '2026-11-15',
                'estado': 'COMPLETADA',
                'habilitado': True,
            }
        )
        self.assertFalse(form_tx.is_valid())
        self.assertIn('monto', form_tx.errors)
        self.assertIn('categoria', form_tx.errors)

        # Auditoría: rechaza estado_anterior == estado_nuevo
        form_aud = forms.HistorialAuditoriaForm(
            data={
                'transaccion': self.transaccion.pk,
                'usuario_responsable': self.usuario.pk,
                'estado_anterior': 'COMPLETADA',
                'estado_nuevo': 'COMPLETADA',
                'motivo': 'Sin cambios',
                'habilitado': True,
            }
        )
        self.assertFalse(form_aud.is_valid())
        self.assertIn('estado_nuevo', form_aud.errors)

        # Indicador: rechaza período con mes inválido
        form_ind = forms.IndicadorGestionForm(
            data={
                'usuario': self.usuario.pk,
                'periodo': '2026-15',
                'total_ingresos': 100000,
                'total_gastos': 50000,
                'porcentaje_uso_presupuesto': '50.00',
                'tendencia': 'ESTABLE',
                'habilitado': True,
            }
        )
        self.assertFalse(form_ind.is_valid())
        self.assertIn('periodo', form_ind.errors)
