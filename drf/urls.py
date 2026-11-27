"""
URL configuration for drf project.
"""
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path, include
from gestionfinanzas_app import views, forms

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

    # Aplicación principal (API REST + CRUD CBV)
    path('gestionfinanzas_app/', include('gestionfinanzas_app.urls')),
]

handler404 = 'gestionfinanzas_app.views.error_404'
