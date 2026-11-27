# FinanzasCentral - Plataforma y API REST de Finanzas Personales (Proyecto 27)

Plataforma financiera desarrollada con **Django** y **Django REST Framework (DRF)** que centraliza la gestión de presupuestos, cuentas financieras, movimientos diarios, trazabilidad de auditoría e indicadores de gestión, ofreciendo tanto **API REST completa** como **CRUD Web completo mediante Vistas Basadas en Clases (CBV) nativas de Django**, formularios `ModelForm` con widgets personalizados y archivos estáticos locales (Bootstrap/Flatly, jQuery y DataTables en español).

---

## 1. Estructura del Proyecto

- `drf/`: Núcleo de configuración Django (`settings.py` desacoplado con `python-decouple`, configuración de `STATICFILES_DIRS`, `urls.py`).
- `gestionfinanzas_app/`: Aplicación principal con:
  - `models.py`: 9 entidades del dominio financiero con validaciones, `choices` y campos opcionales (`blank=True`).
  - `forms.py`: Formularios `ModelForm` centralizados con widgets personalizados (`TextInput`, `NumberInput`, `EmailInput`, `DateInput`, `Select`, `Textarea`, `CheckboxInput`) y formularios dedicados de habilitación/deshabilitación.
  - `views.py`: Vista pública `index()` con métricas en vivo desde MySQL, vista personalizada `error_404()`, 9 `ModelViewSet` (DRF) y 54 vistas CBV nativas (`ListView`, `DetailView`, `CreateView`, `UpdateView`, `Deshabilitar`, `DeleteView`).
  - `serializer.py`: Serializadores DRF para las 9 entidades.
  - `urls.py`: Enrutador `DefaultRouter` para la API REST y rutas nombradas para todas las vistas CBV web.
  - `admin.py`: Registro completo de modelos en Django Admin.
  - `fixtures/`: Datos iniciales (`data_perfiles.json`, `data_tipos_cuenta.json`, `data_categorias.json`).
  - `templates/`: Plantilla base (`base.html`), bienvenida pública (`index.html`), error `404.html` y plantillas CRUD organizadas por entidad.
- `static/`: Archivos estáticos locales (`css/flatly.css`, `css/datatables.css`, `css/estilos.css`, `js/bootstrap.bundle.js`, `js/jquery_v4.0.0.js`, `js/datatables.js`, `js/datatables_default.js`, `js/gestionfinanzas_app/tablas.js`, `images/logo.svg`).
- `scripts_sql/`: 3 scripts SQL separados para reconstruir la base de datos:
  - `01_crear_base_datos.sql`: Creación de la base de datos MySQL.
  - `02_crear_usuario.sql`: Creación del usuario de aplicación.
  - `03_asignar_permisos.sql`: Asignación de privilegios sobre la base de datos.
- `.env`: Variables de entorno (`DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `SECRET_KEY`, `DEBUG`).
- `requirements.txt`: Dependencias del entorno virtual.

---

## 2. Modelo de Datos Implementado (9 Entidades con CRUD Completo)

1. **PerfilAcceso**: Roles de seguridad y niveles de permiso (`TOTAL`, `LECTURA_ESCRITURA`, `ESTANDAR`, `SOLO_LECTURA`).
2. **TipoCuenta**: Catálogo de tipos de cuentas (Corriente, Vista/RUT, Ahorro, Efectivo).
3. **Usuario**: Usuarios individuales que operan en la plataforma (RUT, correo, teléfono y perfil).
4. **Categoria**: Clasificación de movimientos (`INGRESO`, `GASTO`, `AHORRO`) con visibilidad pública o privada.
5. **Cuenta**: Cuentas bancarias o billeteras por usuario con `saldo_inicial` y `saldo_actual`.
6. **Presupuesto**: Límites presupuestarios por usuario, categoría y vigencia con seguimiento de ejecución.
7. **Transaccion**: Movimientos diarios (`INGRESO`, `GASTO`, `TRANSFERENCIA`), estados (`PENDIENTE`, `COMPLETADA`, `OBSERVADA`, `ANULADA`) y marcado de situaciones excepcionales.
8. **HistorialAuditoria**: Registro histórico de auditoría ante cambios de estado en las transacciones.
9. **IndicadorGestion**: Resumen periódico de ingresos, gastos, porcentaje de uso presupuestario y tendencia.

> Todas las entidades implementan las 5 vistas CBV obligatorias (`ListView`, `DetailView`, `CreateView`, `UpdateView`, `DeleteView`) más una vista adicional de control lógico (`Deshabilitar`/`Habilitar`), sin omitir ninguna entidad del modelo.

---

## 3. Instalación y Puesta en Marcha Paso a Paso

### Paso 1: Activar el Ambiente Virtual e Instalar Dependencias
```powershell
python -m venv ambiente
.\ambiente\Scripts\Activate
pip install -r requirements.txt
```

### Paso 2: Configurar la Base de Datos en MySQL
Ejecutar en MySQL los 3 scripts de `scripts_sql/` en orden:
1. `scripts_sql/01_crear_base_datos.sql`
2. `scripts_sql/02_crear_usuario.sql`
3. `scripts_sql/03_asignar_permisos.sql`

### Paso 3: Verificar el archivo `.env`
En la raíz del proyecto (junto a `manage.py`) debe existir `.env` con las variables leídas por `drf/settings.py`:
```env
SECRET_KEY='django-insecure-+y2+wl@@8)=ym5*&b!ljq7=)xr2&vv4hx_03a&5yd9a@u*&f-_'
DEBUG=True
DB_NAME='finanzas_db'
DB_HOST='localhost'
DB_PORT='3306'
DB_USER='finanzas_user'
DB_PASSWORD='Finanzas2026!'
```

### Paso 4: Aplicar Migraciones y Cargar Fixtures Iniciales
```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py loaddata data_perfiles data_tipos_cuenta data_categorias data_demo
```

### Paso 5: Iniciar el Servidor
```powershell
python manage.py runserver
```

---

## 4. Rutas Principales

### Vista Pública y Autenticación
- **Bienvenida pública (raíz):** `http://127.0.0.1:8000/` y `http://127.0.0.1:8000/inicio/`
- **Iniciar sesión:** `http://127.0.0.1:8000/login/`
- **Registro de usuarios:** `http://127.0.0.1:8000/registro/`
- **Cerrar sesión:** `http://127.0.0.1:8000/logout/` (POST)
- **Panel financiero protegido (`@login_required`):** `http://127.0.0.1:8000/dashboard/`

> Todas las vistas CRUD basadas en clases están protegidas con `LoginRequiredMixin` y todos los endpoints de la API REST están protegidos con `SessionAuthentication`, `BasicAuthentication` e `IsAuthenticated`.

### CRUD Web (Vistas Basadas en Clases - CBV)
Cada entidad dispone de listado, creación, detalle, edición, cambio de estado (habilitar/deshabilitar) y eliminación con confirmación:
- **Perfiles de Acceso:** `/gestionfinanzas_app/grupo_perfil/listado_perfiles/`
- **Tipos de Cuenta:** `/gestionfinanzas_app/grupo_tipo_cuenta/listado_tipos_cuenta/`
- **Usuarios:** `/gestionfinanzas_app/grupo_usuario/listado_usuarios/`
- **Categorías:** `/gestionfinanzas_app/grupo_categoria/listado_categorias/`
- **Cuentas Financieras:** `/gestionfinanzas_app/grupo_cuenta/listado_cuentas/`
- **Presupuestos:** `/gestionfinanzas_app/grupo_presupuesto/listado_presupuestos/`
- **Transacciones:** `/gestionfinanzas_app/grupo_transaccion/listado_transacciones/`
- **Historial de Auditoría:** `/gestionfinanzas_app/grupo_auditoria/listado_auditorias/`
- **Indicadores de Gestión:** `/gestionfinanzas_app/grupo_indicador/listado_indicadores/`

### API REST (Django REST Framework - Acumulativa)
- **Raíz de la API:** `http://127.0.0.1:8000/gestionfinanzas_app/`
- Endpoints CRUD (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`): `perfiles-acceso/`, `tipos-cuenta/`, `usuarios/`, `categorias/`, `cuentas/`, `presupuestos/`, `transacciones/`, `historial-auditoria/`, `indicadores-gestion/`.
