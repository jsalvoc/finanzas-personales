"""
URL configuration for drf project.
"""
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path, re_path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions

from gestionfinanzas_app import forms, views

schema_view = get_schema_view(
    openapi.Info(
        title='FinanzasCentral API',
        default_version='v1',
        description=(
            'API REST de la plataforma FinanzasCentral para la gestión integral de '
            'cuentas financieras, transacciones, presupuestos, categorías, perfiles '
            'de acceso, historial de auditoría e indicadores de gestión. '
            'Protegida mediante autenticación por sesión/básica y control de acceso '
            'basado en grupos y permisos CRUD de Django.'
        ),
        terms_of_service='https://github.com/jsalvoc/finanzas-personales',
        contact=openapi.Contact(email='soporte@finanzascentral.cl'),
        license=openapi.License(name='MIT License'),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='index'),
    path('inicio/', views.index, name='inicio'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # Autenticación y control de acceso
    path('accounts/', include('django.contrib.auth.urls')),
    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='registration/login.html',
            authentication_form=forms.LoginForm,
            redirect_authenticated_user=True,
        ),
        name='login',
    ),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('registro/', views.registro, name='registro'),

    # Documentación OpenAPI (Swagger y ReDoc mediante drf-yasg)
    re_path(
        r'^swagger(?P<format>\.json|\.yaml)$',
        schema_view.without_ui(cache_timeout=0),
        name='schema-json',
    ),
    path(
        'swagger/',
        schema_view.with_ui('swagger', cache_timeout=0),
        name='schema-swagger-ui',
    ),
    path(
        'redoc/',
        schema_view.with_ui('redoc', cache_timeout=0),
        name='schema-redoc',
    ),

    # Aplicación principal (API REST + CRUD CBV)
    path('gestionfinanzas_app/', include('gestionfinanzas_app.urls')),
]

handler403 = 'gestionfinanzas_app.views.error_403'
handler404 = 'gestionfinanzas_app.views.error_404'
