# FinanzasCentral — Plataforma y API REST de Finanzas Personales (Proyecto 27)

Plataforma financiera desarrollada con **Django**, **Django REST Framework (DRF)** y **drf-yasg (OpenAPI / Swagger / ReDoc)** que centraliza la gestión de presupuestos, cuentas financieras, movimientos diarios, trazabilidad de auditoría e indicadores de gestión.

Incluye **API REST completa**, **CRUD Web con Vistas Basadas en Clases (CBV) nativas**, **autenticación basada en sesiones**, **autorización granular mediante grupos y permisos (`LoginRequiredMixin` + `PermissionRequiredMixin` + `StrictDjangoModelPermissions`)** y **documentación interactiva Swagger y ReDoc**.

---

## 1. Estructura del Proyecto

- `drf/`: Núcleo de configuración Django:
  - `settings.py`: Configuración desacoplada con `python-decouple` (`.env`), motor MySQL (con SQLite automático en memoria al ejecutar `manage.py test`), sesiones seguras, DRF y `SWAGGER_SETTINGS` / `REDOC_SETTINGS`.
  - `urls.py`: Enrutamiento principal, autenticación (`/login/`, `/logout/`, `/registro/`, `/accounts/`), documentación OpenAPI (`/swagger/`, `/redoc/`, `/swagger.json`), y manejadores personalizados `handler403` y `handler404`.
- `gestionfinanzas_app/`: Aplicación principal:
  - `models.py`: 9 entidades del dominio financiero con validaciones, `choices` y propiedades auxiliares.
  - `forms.py`: Formularios `ModelForm` centralizados con widgets Bootstrap, validaciones estrictas de negocio y formularios de autenticación/registro.
  - `validators.py`: Validador personalizado de complejidad de contraseñas (`PasswordComplejidadValidator`).
  - `permissions.py`: `PermisoCRUDMixin` (`LoginRequiredMixin` + `PermissionRequiredMixin` con respuesta HTTP `403` personalizada) y `StrictDjangoModelPermissions` para la API REST.
  - `views.py`: Portada pública `index()`, panel protegido `dashboard()` con seguimiento de sesión, `registro()`, `error_403()`, `error_404()`, 9 `ModelViewSet` documentados y 54 vistas CBV protegidas con permisos CRUD.
  - `serializer.py`: Serializadores DRF para las 9 entidades.
  - `urls.py`: `DefaultRouter` para la API REST y 54 rutas CBV nombradas.
  - `admin.py`: Registro personalizado de los 9 modelos junto a la administración nativa de usuarios, grupos y permisos.
  - `management/commands/configurar_roles.py`: Comando idempotente para crear grupos, asignar permisos CRUD y crear usuarios de demostración.
  - `fixtures/`: Datos iniciales (`data_perfiles.json`, `data_tipos_cuenta.json`, `data_categorias.json`, `data_demo.json`).
  - `templates/`: `base.html`, `index.html`, `dashboard.html`, `403.html`, `404.html`, `registration/` y plantillas CRUD para las 9 entidades.
  - `tests.py`: Pruebas automatizadas de vistas públicas, login/logout, sesiones, `LoginRequiredMixin`, `PermissionRequiredMixin` (403), API REST, grupos y documentación Swagger/ReDoc.
- `static/`: Archivos estáticos locales (Bootstrap/Flatly, jQuery, DataTables en español, `validaciones.js` para validaciones/autoformato en vivo y estilos propios).
- `scripts_sql/`: Scripts SQL separados para MySQL (`01_crear_base_datos.sql`, `02_crear_usuario.sql`, `03_asignar_permisos.sql`).
- `.env.example`: Plantilla segura de variables de entorno (`.env` real está excluido en `.gitignore`).
- `evidencias.pdf`: Documento PDF con las evidencias de ejecución (login, logout, acceso autorizado, HTTP 403, grupos, permisos, Swagger y ReDoc).
- `requirements.txt`: Dependencias exactas del entorno virtual (incluyendo `drf-yasg`).

---

## 2. Modelo de Datos (9 Entidades con CRUD Completo)

1. **PerfilAcceso**: Roles de seguridad y niveles de permiso (`TOTAL`, `LECTURA_ESCRITURA`, `ESTANDAR`, `SOLO_LECTURA`).
2. **TipoCuenta**: Catálogo de tipos de cuentas (Corriente, Vista/RUT, Ahorro, Efectivo).
3. **Usuario**: Usuarios individuales que operan en la plataforma (RUT, correo, teléfono y perfil).
4. **Categoria**: Clasificación de movimientos (`INGRESO`, `GASTO`, `AHORRO`) con visibilidad pública o privada.
5. **Cuenta**: Cuentas bancarias o billeteras por usuario con `saldo_inicial` y `saldo_actual`.
6. **Presupuesto**: Límites presupuestarios por usuario, categoría y vigencia con seguimiento de ejecución.
7. **Transaccion**: Movimientos diarios (`INGRESO`, `GASTO`, `TRANSFERENCIA`), estados (`PENDIENTE`, `COMPLETADA`, `OBSERVADA`, `ANULADA`) y marcado de situaciones excepcionales.
8. **HistorialAuditoria**: Registro histórico de auditoría ante cambios de estado en las transacciones.
9. **IndicadorGestion**: Resumen periódico de ingresos, gastos, porcentaje de uso presupuestario y tendencia.

---

## 3. Seguridad, Autenticación, Grupos y Permisos

### Autenticación y Gestión de Sesiones
- Autenticación basada en sesiones de Django (`django.contrib.sessions.backends.db`).
- Configuración segura en `drf/settings.py`: `SESSION_COOKIE_AGE = 3600`, `SESSION_EXPIRE_AT_BROWSER_CLOSE = True`, `SESSION_SAVE_EVERY_REQUEST = True`, `SESSION_COOKIE_HTTPONLY = True`, `CSRF_COOKIE_HTTPONLY = True`.
- Todas las vistas CBV heredan de `PermisoCRUDMixin` (`LoginRequiredMixin` + `PermissionRequiredMixin`):
  - Usuarios anónimos son redirigidos a `/login/`.
  - Usuarios autenticados sin el permiso requerido reciben **HTTP 403 Forbidden** con plantilla `403.html`.
- Todos los ViewSets de la API REST exigen `SessionAuthentication` / `BasicAuthentication` y `StrictDjangoModelPermissions` (`view`, `add`, `change`, `delete`).

### Grupos y Matriz de Permisos (`manage.py configurar_roles`)

| Grupo | Permisos Asignados | Usuario Demo |
|---|---|---|
| **Administrador** | `view`, `add`, `change`, `delete` en las 9 entidades (36 permisos) | `admin_finanzas` (y `admin`) |
| **Operador Financiero** | `view`, `add`, `change` en Cuentas, Transacciones, Presupuestos, Categorías, Tipos de Cuenta e Indicadores; `view` en Usuarios y Auditoría (sin `delete` ni Perfiles de Acceso) | `operador_demo` |
| **Usuario Estandar** | `view`, `add`, `change` en Cuentas, Transacciones y Presupuestos; `view` en Categorías, Tipos de Cuenta e Indicadores *(asignado automáticamente en `/registro/`)* | `usuario_demo` |
| **Auditor Solo Lectura** | Únicamente `view` en las 9 entidades (sin crear, editar ni eliminar) | `auditor_demo` |

---

## 4. Instalación y Puesta en Marcha Paso a Paso

### Paso 1: Crear y Activar el Ambiente Virtual e Instalar Dependencias
```powershell
python -m venv ambiente
.\ambiente\Scripts\Activate
pip install -r requirements.txt
```

### Paso 2: Configurar Variables de Entorno (`.env`)
Copiar `.env.example` a `.env` en la raíz del proyecto y completar las credenciales locales:
```powershell
Copy-Item .env.example .env
```
Variables requeridas en `.env`: `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `DB_NAME`, `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`.

### Paso 3: Configurar la Base de Datos en MySQL
Ejecutar en MySQL los 3 scripts de `scripts_sql/` en orden:
1. `scripts_sql/01_crear_base_datos.sql`
2. `scripts_sql/02_crear_usuario.sql`
3. `scripts_sql/03_asignar_permisos.sql`

### Paso 4: Aplicar Migraciones, Cargar Datos y Configurar Grupos/Permisos
```powershell
python manage.py migrate
python manage.py loaddata data_perfiles data_tipos_cuenta data_categorias data_demo
python manage.py createsuperuser
python manage.py configurar_roles
```
*(Opcionalmente puedes definir la clave de los usuarios demo con `python manage.py configurar_roles --password "<clave_de_prueba>"`.)*

### Paso 5: Ejecutar Pruebas y Levantar el Servidor
```powershell
python manage.py test gestionfinanzas_app
python manage.py runserver
```

---

## 5. Rutas Principales

### Acceso Web y Autenticación
- **Inicio público:** `http://127.0.0.1:8000/` y `http://127.0.0.1:8000/inicio/`
- **Iniciar sesión:** `http://127.0.0.1:8000/login/`
- **Registro de usuarios:** `http://127.0.0.1:8000/registro/`
- **Cerrar sesión:** `http://127.0.0.1:8000/logout/` (`POST`)
- **Panel financiero (`@login_required`):** `http://127.0.0.1:8000/dashboard/`
- **Administración Django (Grupos y Permisos):** `http://127.0.0.1:8000/admin/`

### Documentación OpenAPI (`drf-yasg`)
- **Swagger UI:** `http://127.0.0.1:8000/swagger/`
- **ReDoc UI:** `http://127.0.0.1:8000/redoc/`
- **Esquema OpenAPI JSON / YAML:** `http://127.0.0.1:8000/swagger.json` y `http://127.0.0.1:8000/swagger.yaml`

### API REST (Django REST Framework)
- **Raíz de la API:** `http://127.0.0.1:8000/gestionfinanzas_app/`
- Endpoints protegidos por permisos CRUD: `perfiles-acceso/`, `tipos-cuenta/`, `usuarios/`, `categorias/`, `cuentas/`, `presupuestos/`, `transacciones/`, `historial-auditoria/`, `indicadores-gestion/`.

### CRUD Web (54 Vistas CBV Protegidas)
- `/gestionfinanzas_app/grupo_perfil/listado_perfiles/`
- `/gestionfinanzas_app/grupo_tipo_cuenta/listado_tipos_cuenta/`
- `/gestionfinanzas_app/grupo_usuario/listado_usuarios/`
- `/gestionfinanzas_app/grupo_categoria/listado_categorias/`
- `/gestionfinanzas_app/grupo_cuenta/listado_cuentas/`
- `/gestionfinanzas_app/grupo_presupuesto/listado_presupuestos/`
- `/gestionfinanzas_app/grupo_transaccion/listado_transacciones/`
- `/gestionfinanzas_app/grupo_auditoria/listado_auditorias/`
- `/gestionfinanzas_app/grupo_indicador/listado_indicadores/`
