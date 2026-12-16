from django.contrib.auth.models import Group, Permission, User
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand

from gestionfinanzas_app import models as mod

MODELOS_APP = [
    mod.PerfilAcceso,
    mod.TipoCuenta,
    mod.Usuario,
    mod.Categoria,
    mod.Cuenta,
    mod.Presupuesto,
    mod.Transaccion,
    mod.HistorialAuditoria,
    mod.IndicadorGestion,
]

MATRIZ_GRUPOS = {
    'Administrador': {
        modelo: ['view', 'add', 'change', 'delete'] for modelo in MODELOS_APP
    },
    'Operador Financiero': {
        mod.Cuenta: ['view', 'add', 'change'],
        mod.Transaccion: ['view', 'add', 'change'],
        mod.Presupuesto: ['view', 'add', 'change'],
        mod.Categoria: ['view', 'add', 'change'],
        mod.TipoCuenta: ['view', 'add', 'change'],
        mod.IndicadorGestion: ['view', 'add', 'change'],
        mod.Usuario: ['view'],
        mod.HistorialAuditoria: ['view'],
    },
    'Usuario Estandar': {
        mod.Cuenta: ['view', 'add', 'change'],
        mod.Transaccion: ['view', 'add', 'change'],
        mod.Presupuesto: ['view', 'add', 'change'],
        mod.Categoria: ['view'],
        mod.TipoCuenta: ['view'],
        mod.IndicadorGestion: ['view'],
    },
    'Auditor Solo Lectura': {
        modelo: ['view'] for modelo in MODELOS_APP
    },
}

USUARIOS_DEMO = [
    {
        'username': 'admin_finanzas',
        'email': 'admin.finanzas@finanzascentral.cl',
        'first_name': 'Camila',
        'last_name': 'Rojas',
        'grupo': 'Administrador',
        'is_staff': True,
    },
    {
        'username': 'operador_demo',
        'email': 'operador@finanzascentral.cl',
        'first_name': 'Matías',
        'last_name': 'Fuentes',
        'grupo': 'Operador Financiero',
        'is_staff': False,
    },
    {
        'username': 'usuario_demo',
        'email': 'usuario@finanzascentral.cl',
        'first_name': 'Valentina',
        'last_name': 'Soto',
        'grupo': 'Usuario Estandar',
        'is_staff': False,
    },
    {
        'username': 'auditor_demo',
        'email': 'auditor@finanzascentral.cl',
        'first_name': 'Diego',
        'last_name': 'Herrera',
        'grupo': 'Auditor Solo Lectura',
        'is_staff': False,
    },
]


def configurar_grupos_y_permisos():
    """Crea o actualiza los grupos y asigna sus permisos nativos de Django."""
    resumen = {}
    for nombre_grupo, reglas_modelos in MATRIZ_GRUPOS.items():
        grupo, _ = Group.objects.get_or_create(name=nombre_grupo)
        permisos_asignar = []
        for modelo, acciones in reglas_modelos.items():
            ct = ContentType.objects.get_for_model(modelo)
            codenames = [f'{accion}_{modelo._meta.model_name}' for accion in acciones]
            perms = Permission.objects.filter(content_type=ct, codename__in=codenames)
            permisos_asignar.extend(perms)
        grupo.permissions.set(permisos_asignar)
        resumen[nombre_grupo] = len(permisos_asignar)
    return resumen


class Command(BaseCommand):
    help = 'Crea o actualiza grupos, permisos CRUD y usuarios de demostración para FinanzasCentral.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--password',
            type=str,
            default='FinanzasDemo2026!',
            help='Contraseña inicial para los usuarios demo creados por el comando.',
        )
        parser.add_argument(
            '--solo-grupos',
            action='store_true',
            help='Crea o actualiza solo los grupos y permisos, sin crear usuarios demo.',
        )

    def handle(self, *args, **options):
        resumen = configurar_grupos_y_permisos()
        for nombre_grupo, total in resumen.items():
            self.stdout.write(
                self.style.SUCCESS(f'Grupo "{nombre_grupo}" configurado con {total} permisos.')
            )

        if options['solo_grupos']:
            return

        password = options['password']
        for datos in USUARIOS_DEMO:
            user, created = User.objects.get_or_create(
                username=datos['username'],
                defaults={
                    'email': datos['email'],
                    'first_name': datos['first_name'],
                    'last_name': datos['last_name'],
                    'is_staff': datos['is_staff'],
                },
            )
            if created:
                user.set_password(password)
                user.save()
            elif user.is_staff != datos['is_staff']:
                user.is_staff = datos['is_staff']
                user.save(update_fields=['is_staff'])

            grupo = Group.objects.get(name=datos['grupo'])
            user.groups.set([grupo])
            estado = 'creado' if created else 'actualizado'
            self.stdout.write(
                self.style.SUCCESS(
                    f'Usuario "{user.username}" ({estado}) -> Grupo: {datos["grupo"]}'
                )
            )

        admin_user = User.objects.filter(username='admin').first()
        if admin_user:
            grupo_admin = Group.objects.get(name='Administrador')
            admin_user.groups.add(grupo_admin)
            self.stdout.write(
                self.style.SUCCESS('Superusuario "admin" vinculado al grupo "Administrador".')
            )
