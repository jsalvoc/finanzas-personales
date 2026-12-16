from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from . import models as mod


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Nombre de Usuario',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingresa tu nombre de usuario',
            'autofocus': True,
        }),
    )
    password = forms.CharField(
        label='Contraseña',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingresa tu contraseña',
        }),
    )


class RegistroUsuarioForm(UserCreationForm):
    email = forms.EmailField(
        label='Correo Electrónico',
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ej: nombre@correo.cl',
        }),
    )
    first_name = forms.CharField(
        label='Nombre',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Tu nombre',
        }),
    )
    last_name = forms.CharField(
        label='Apellido',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Tu apellido',
        }),
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Elige un nombre de usuario (sin espacios)',
            'autocomplete': 'username',
        })
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Mín. 8 caracteres, Aa1!',
            'autocomplete': 'new-password',
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Repite la contraseña exacta',
            'autocomplete': 'new-password',
        })
        self.error_messages['password_mismatch'] = (
            'Las contraseñas ingresadas no coinciden. Verifica ambos campos.'
        )

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'Ya existe una cuenta registrada con este correo electrónico.'
            )
        return email


class PerfilAccesoForm(forms.ModelForm):
    class Meta:
        model = mod.PerfilAcceso
        fields = ['codigo', 'nombre', 'nivel_permiso', 'descripcion', 'habilitado']
        widgets = {
            'codigo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: PERF-ADMIN',
                'type': 'text',
            }),
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Administrador Financiero',
                'type': 'text',
            }),
            'nivel_permiso': forms.Select(attrs={
                'class': 'form-select',
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Describe el alcance y responsabilidades del perfil...',
                'rows': 3,
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class DeshabilitarPerfilAccesoForm(forms.ModelForm):
    class Meta:
        model = mod.PerfilAcceso
        fields = ['habilitado']
        widgets = {
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class TipoCuentaForm(forms.ModelForm):
    class Meta:
        model = mod.TipoCuenta
        fields = ['codigo', 'nombre', 'descripcion', 'habilitado']
        widgets = {
            'codigo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: CTA-CORR',
                'type': 'text',
            }),
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Cuenta Corriente',
                'type': 'text',
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Características principales de este tipo de cuenta...',
                'rows': 3,
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class DeshabilitarTipoCuentaForm(forms.ModelForm):
    class Meta:
        model = mod.TipoCuenta
        fields = ['habilitado']
        widgets = {
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class UsuarioForm(forms.ModelForm):
    class Meta:
        model = mod.Usuario
        fields = ['nombre', 'rut', 'correo', 'telefono', 'perfil', 'habilitado']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: María González Pérez',
                'type': 'text',
            }),
            'rut': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 18.456.789-2',
                'type': 'text',
            }),
            'correo': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: usuario@correo.cl',
                'type': 'email',
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: +56912345678',
                'type': 'tel',
            }),
            'perfil': forms.Select(attrs={
                'class': 'form-select',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class DeshabilitarUsuarioForm(forms.ModelForm):
    class Meta:
        model = mod.Usuario
        fields = ['habilitado']
        widgets = {
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class CategoriaForm(forms.ModelForm):
    class Meta:
        model = mod.Categoria
        fields = ['nombre', 'tipo', 'descripcion', 'es_privada', 'habilitado']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Alimentación y Supermercado',
                'type': 'text',
            }),
            'tipo': forms.Select(attrs={
                'class': 'form-select',
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Detalle de los movimientos incluidos en esta categoría...',
                'rows': 3,
            }),
            'es_privada': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class DeshabilitarCategoriaForm(forms.ModelForm):
    class Meta:
        model = mod.Categoria
        fields = ['habilitado']
        widgets = {
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class CuentaForm(forms.ModelForm):
    class Meta:
        model = mod.Cuenta
        fields = [
            'nombre',
            'institucion',
            'usuario',
            'tipo_cuenta',
            'saldo_inicial',
            'saldo_actual',
            'es_privada',
            'habilitado',
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Cuenta Corriente Principal',
                'type': 'text',
            }),
            'institucion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Banco de Chile / BancoEstado',
                'type': 'text',
            }),
            'usuario': forms.Select(attrs={
                'class': 'form-select',
            }),
            'tipo_cuenta': forms.Select(attrs={
                'class': 'form-select',
            }),
            'saldo_inicial': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0',
                'step': '1',
            }),
            'saldo_actual': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0',
                'step': '1',
            }),
            'es_privada': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class DeshabilitarCuentaForm(forms.ModelForm):
    class Meta:
        model = mod.Cuenta
        fields = ['habilitado']
        widgets = {
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class PresupuestoForm(forms.ModelForm):
    class Meta:
        model = mod.Presupuesto
        fields = [
            'nombre',
            'usuario',
            'categoria',
            'monto_limite',
            'monto_ejecutado',
            'fecha_inicio',
            'fecha_fin',
            'estado',
            'habilitado',
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Presupuesto Mensual Supermercado',
                'type': 'text',
            }),
            'usuario': forms.Select(attrs={
                'class': 'form-select',
            }),
            'categoria': forms.Select(attrs={
                'class': 'form-select',
            }),
            'monto_limite': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 350000',
                'min': '0',
                'step': '1',
            }),
            'monto_ejecutado': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 120000',
                'min': '0',
                'step': '1',
            }),
            'fecha_inicio': forms.DateInput(
                format='%Y-%m-%d',
                attrs={
                    'class': 'form-control',
                    'type': 'date',
                },
            ),
            'fecha_fin': forms.DateInput(
                format='%Y-%m-%d',
                attrs={
                    'class': 'form-control',
                    'type': 'date',
                },
            ),
            'estado': forms.Select(attrs={
                'class': 'form-select',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        fecha_inicio = cleaned_data.get('fecha_inicio')
        fecha_fin = cleaned_data.get('fecha_fin')
        if fecha_inicio and fecha_fin and fecha_fin < fecha_inicio:
            self.add_error('fecha_fin', 'La fecha de término debe ser igual o posterior a la fecha de inicio.')
        return cleaned_data


class DeshabilitarPresupuestoForm(forms.ModelForm):
    class Meta:
        model = mod.Presupuesto
        fields = ['habilitado']
        widgets = {
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class TransaccionForm(forms.ModelForm):
    class Meta:
        model = mod.Transaccion
        fields = [
            'cuenta',
            'categoria',
            'tipo_movimiento',
            'monto',
            'fecha',
            'estado',
            'descripcion',
            'es_excepcional',
            'habilitado',
        ]
        widgets = {
            'cuenta': forms.Select(attrs={
                'class': 'form-select',
            }),
            'categoria': forms.Select(attrs={
                'class': 'form-select',
            }),
            'tipo_movimiento': forms.Select(attrs={
                'class': 'form-select',
            }),
            'monto': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 45000',
                'min': '1',
                'step': '1',
            }),
            'fecha': forms.DateInput(
                format='%Y-%m-%d',
                attrs={
                    'class': 'form-control',
                    'type': 'date',
                },
            ),
            'estado': forms.Select(attrs={
                'class': 'form-select',
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Detalle o glosa del movimiento financiero...',
                'rows': 3,
            }),
            'es_excepcional': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }

    def clean_monto(self):
        monto = self.cleaned_data.get('monto')
        if monto is not None and monto <= 0:
            raise forms.ValidationError('El monto de la transacción debe ser mayor a cero.')
        return monto


class DeshabilitarTransaccionForm(forms.ModelForm):
    class Meta:
        model = mod.Transaccion
        fields = ['habilitado']
        widgets = {
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class HistorialAuditoriaForm(forms.ModelForm):
    class Meta:
        model = mod.HistorialAuditoria
        fields = [
            'transaccion',
            'usuario_responsable',
            'estado_anterior',
            'estado_nuevo',
            'motivo',
            'habilitado',
        ]
        widgets = {
            'transaccion': forms.Select(attrs={
                'class': 'form-select',
            }),
            'usuario_responsable': forms.Select(attrs={
                'class': 'form-select',
            }),
            'estado_anterior': forms.Select(attrs={
                'class': 'form-select',
            }),
            'estado_nuevo': forms.Select(attrs={
                'class': 'form-select',
            }),
            'motivo': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Justificación o detalle del cambio de estado auditado...',
                'rows': 3,
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class DeshabilitarHistorialAuditoriaForm(forms.ModelForm):
    class Meta:
        model = mod.HistorialAuditoria
        fields = ['habilitado']
        widgets = {
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class IndicadorGestionForm(forms.ModelForm):
    class Meta:
        model = mod.IndicadorGestion
        fields = [
            'usuario',
            'periodo',
            'total_ingresos',
            'total_gastos',
            'porcentaje_uso_presupuesto',
            'tendencia',
            'habilitado',
        ]
        widgets = {
            'usuario': forms.Select(attrs={
                'class': 'form-select',
            }),
            'periodo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 2026-11',
                'type': 'text',
            }),
            'total_ingresos': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0',
                'min': '0',
                'step': '1',
            }),
            'total_gastos': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0',
                'min': '0',
                'step': '1',
            }),
            'porcentaje_uso_presupuesto': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 72.50',
                'min': '0',
                'max': '999.99',
                'step': '0.01',
            }),
            'tendencia': forms.Select(attrs={
                'class': 'form-select',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class DeshabilitarIndicadorGestionForm(forms.ModelForm):
    class Meta:
        model = mod.IndicadorGestion
        fields = ['habilitado']
        widgets = {
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }
