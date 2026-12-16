from datetime import date
import re
from decimal import Decimal

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from . import models as mod

REGEX_SOLO_LETRAS = re.compile(r"^[A-Za-zÁÉÍÓÚáéíóúÑñÜü\s'-]+$")
REGEX_NOMBRE_CATALOGO = re.compile(r"^[A-Za-zÁÉÍÓÚáéíóúÑñÜü\s/\-&(),.]+$")
REGEX_CODIGO = re.compile(r"^[A-Za-z0-9_-]+$")
REGEX_TELEFONO_CHILE = re.compile(r"^\+56 9 \d{4} \d{4}$")
REGEX_PERIODO = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
MAX_MONTO = Decimal('999999999999')


def _a_title_case(texto):
    def _cap(palabra):
        if not palabra:
            return palabra
        return palabra[0].upper() + palabra[1:].lower()

    return ' '.join(_cap(p) for p in texto.split())


def _validar_solo_letras(valor, nombre_campo):
    valor = (valor or '').strip()
    if not valor:
        return valor
    if not REGEX_SOLO_LETRAS.match(valor):
        raise forms.ValidationError(
            f'El campo {nombre_campo} solo puede contener letras y espacios (sin números ni símbolos).'
        )
    if len(valor) < 2:
        raise forms.ValidationError(f'El campo {nombre_campo} debe tener al menos 2 caracteres.')
    return _a_title_case(valor)


def _validar_telefono_chile(valor):
    texto = (valor or '').strip()
    solo_digitos = re.sub(r'\D', '', texto)
    if solo_digitos.startswith('569'):
        digitos_locales = solo_digitos[3:]
    elif texto.startswith('+56 9'):
        digitos_locales = re.sub(r'\D', '', texto[5:])
    else:
        digitos_locales = solo_digitos

    if len(digitos_locales) != 8:
        raise forms.ValidationError(
            'El teléfono debe tener exactamente 8 dígitos después de +56 9 (formato: +56 9 XXXX XXXX).'
        )
    return f'+56 9 {digitos_locales[:4]} {digitos_locales[4:]}'


def _validar_nombre_catalogo(valor, nombre_campo):
    valor = (valor or '').strip()
    if not valor:
        return valor
    if not REGEX_NOMBRE_CATALOGO.match(valor):
        raise forms.ValidationError(
            f'El campo {nombre_campo} no puede contener números ni caracteres inválidos.'
        )
    if len(valor) < 3:
        raise forms.ValidationError(f'El campo {nombre_campo} debe tener al menos 3 caracteres.')
    return ' '.join(valor.split())


def _validar_codigo(valor, nombre_campo='código'):
    valor = (valor or '').strip().upper()
    if not REGEX_CODIGO.match(valor):
        raise forms.ValidationError(
            f'El {nombre_campo} solo permite letras, números, guiones (-) o guion bajo (_), sin espacios.'
        )
    if len(valor) < 3:
        raise forms.ValidationError(f'El {nombre_campo} debe tener al menos 3 caracteres.')
    return valor


def _validar_rut_chileno(valor):
    limpio = (valor or '').strip().upper().replace('.', '').replace(' ', '')
    if not re.match(r'^\d{7,8}-[\dK]$', limpio):
        raise forms.ValidationError(
            'Ingresa un RUT chileno válido con guion y dígito verificador (ej.: 18.452.910-6).'
        )
    cuerpo, dv = limpio.split('-')
    factores = [2, 3, 4, 5, 6, 7]
    suma = sum(int(digito) * factores[i % 6] for i, digito in enumerate(reversed(cuerpo)))
    resto = 11 - (suma % 11)
    dv_esperado = '0' if resto == 11 else ('K' if resto == 10 else str(resto))
    if dv != dv_esperado:
        raise forms.ValidationError(
            f'El dígito verificador del RUT no es válido (para {cuerpo} corresponde "-{dv_esperado}").'
        )
    cuerpo_formateado = f'{int(cuerpo):,}'.replace(',', '.')
    return f'{cuerpo_formateado}-{dv}'


def _traducir_selects(form):
    """Reemplaza el empty_label por defecto en todos los ModelChoiceField del formulario."""
    for field in form.fields.values():
        if isinstance(field, forms.ModelChoiceField):
            field.empty_label = '— Selecciona una opción —'


def _validar_monto_rango(valor, nombre_campo, minimo=Decimal('0'), maximo=MAX_MONTO):
    if valor is None:
        return valor
    if valor < minimo:
        if minimo == Decimal('1'):
            raise forms.ValidationError(f'El {nombre_campo} debe ser mayor a cero.')
        raise forms.ValidationError(f'El {nombre_campo} no puede ser negativo.')
    if valor > maximo:
        raise forms.ValidationError(
            f'El {nombre_campo} no puede superar los 12 dígitos (${int(maximo):,}).'.replace(',', '.')
        )
    return valor


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Nombre de Usuario',
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingresa tu nombre de usuario',
            'maxlength': '150',
            'data-validacion': 'username',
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
        max_length=100,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ej: nombre@correo.cl',
            'maxlength': '100',
            'data-validacion': 'email',
        }),
    )
    first_name = forms.CharField(
        label='Nombre',
        required=False,
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Tu nombre (solo letras)',
            'maxlength': '50',
            'data-validacion': 'solo-letras',
        }),
    )
    last_name = forms.CharField(
        label='Apellido',
        required=False,
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Tu apellido (solo letras)',
            'maxlength': '50',
            'data-validacion': 'solo-letras',
        }),
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].max_length = 30
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Elige un nombre de usuario (sin espacios)',
            'autocomplete': 'username',
            'maxlength': '30',
            'data-validacion': 'username',
        })
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Mín. 8 caracteres, Aa1.',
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

    def clean_first_name(self):
        return _validar_solo_letras(self.cleaned_data.get('first_name'), 'nombre')

    def clean_last_name(self):
        return _validar_solo_letras(self.cleaned_data.get('last_name'), 'apellido')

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
                'maxlength': '20',
                'data-validacion': 'codigo',
            }),
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Administrador Financiero',
                'type': 'text',
                'maxlength': '50',
                'data-validacion': 'solo-letras-catalogo',
            }),
            'nivel_permiso': forms.Select(attrs={
                'class': 'form-select',
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Describe el alcance y responsabilidades del perfil...',
                'rows': 3,
                'maxlength': '200',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }

    def clean_codigo(self):
        codigo = _validar_codigo(self.cleaned_data.get('codigo'))
        qs = mod.PerfilAcceso.objects.filter(codigo__iexact=codigo)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError('Ya existe un perfil de acceso con este código.')
        return codigo

    def clean_nombre(self):
        return _validar_nombre_catalogo(self.cleaned_data.get('nombre'), 'nombre del perfil')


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
                'maxlength': '15',
                'data-validacion': 'codigo',
            }),
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Cuenta Corriente',
                'type': 'text',
                'maxlength': '50',
                'data-validacion': 'solo-letras-catalogo',
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Características principales de este tipo de cuenta...',
                'rows': 3,
                'maxlength': '150',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }

    def clean_codigo(self):
        codigo = _validar_codigo(self.cleaned_data.get('codigo'))
        qs = mod.TipoCuenta.objects.filter(codigo__iexact=codigo)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError('Ya existe un tipo de cuenta con este código.')
        return codigo

    def clean_nombre(self):
        nombre = _validar_nombre_catalogo(self.cleaned_data.get('nombre'), 'nombre del tipo de cuenta')
        qs = mod.TipoCuenta.objects.filter(nombre__iexact=nombre)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError('Ya existe un tipo de cuenta con este nombre.')
        return nombre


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
                'maxlength': '150',
                'data-validacion': 'solo-letras',
            }),
            'rut': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 18.452.910-6',
                'type': 'text',
                'maxlength': '12',
                'data-validacion': 'rut',
            }),
            'correo': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: usuario@correo.cl',
                'type': 'email',
                'maxlength': '100',
                'data-validacion': 'email',
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+56 9 1234 5678',
                'type': 'tel',
                'maxlength': '15',
                'inputmode': 'numeric',
                'data-validacion': 'telefono',
            }),
            'perfil': forms.Select(attrs={
                'class': 'form-select',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _traducir_selects(self)
        self.fields['telefono'].required = True
        if not self.instance.pk and not self.initial.get('telefono'):
            self.initial['telefono'] = '+56 9 '
            self.fields['telefono'].initial = '+56 9 '

    def clean_nombre(self):
        return _validar_solo_letras(self.cleaned_data.get('nombre'), 'nombre')

    def clean_rut(self):
        rut = _validar_rut_chileno(self.cleaned_data.get('rut'))
        qs = mod.Usuario.objects.filter(rut__iexact=rut)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError('Ya existe un usuario registrado con este RUT.')
        return rut

    def clean_correo(self):
        correo = (self.cleaned_data.get('correo') or '').strip().lower()
        qs = mod.Usuario.objects.filter(correo__iexact=correo)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError('Ya existe un usuario registrado con este correo electrónico.')
        return correo

    def clean_telefono(self):
        return _validar_telefono_chile(self.cleaned_data.get('telefono'))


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
                'maxlength': '50',
                'data-validacion': 'solo-letras-catalogo',
            }),
            'tipo': forms.Select(attrs={
                'class': 'form-select',
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Detalle de los movimientos incluidos en esta categoría...',
                'rows': 3,
                'maxlength': '150',
            }),
            'es_privada': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }

    def clean_nombre(self):
        return _validar_nombre_catalogo(self.cleaned_data.get('nombre'), 'nombre de categoría')

    def clean(self):
        cleaned_data = super().clean()
        nombre = cleaned_data.get('nombre')
        tipo = cleaned_data.get('tipo')
        if nombre and tipo:
            qs = mod.Categoria.objects.filter(nombre__iexact=nombre, tipo=tipo)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                self.add_error('nombre', 'Ya existe una categoría con este nombre y tipo.')
        return cleaned_data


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
                'maxlength': '60',
            }),
            'institucion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Banco de Chile / BancoEstado',
                'type': 'text',
                'maxlength': '60',
                'data-validacion': 'solo-letras-catalogo',
            }),
            'usuario': forms.Select(attrs={
                'class': 'form-select',
            }),
            'tipo_cuenta': forms.Select(attrs={
                'class': 'form-select',
            }),
            'saldo_inicial': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 500000',
                'type': 'text',
                'inputmode': 'numeric',
                'autocomplete': 'off',
                'maxlength': '12',
                'data-validacion': 'entero-positivo',
                'data-max-digits': '12',
            }),
            'saldo_actual': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 500000',
                'type': 'text',
                'inputmode': 'numeric',
                'autocomplete': 'off',
                'maxlength': '12',
                'data-validacion': 'entero-positivo',
                'data-max-digits': '12',
            }),
            'es_privada': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _traducir_selects(self)

    def clean_nombre(self):
        nombre = (self.cleaned_data.get('nombre') or '').strip()
        if len(nombre) < 3:
            raise forms.ValidationError('El nombre de la cuenta debe tener al menos 3 caracteres.')
        if nombre.isdigit():
            raise forms.ValidationError('El nombre de la cuenta no puede contener solo números.')
        return nombre

    def clean_institucion(self):
        institucion = (self.cleaned_data.get('institucion') or '').strip()
        if not institucion:
            return institucion
        return _validar_nombre_catalogo(institucion, 'institución financiera')

    def clean_saldo_inicial(self):
        return _validar_monto_rango(self.cleaned_data.get('saldo_inicial'), 'saldo inicial', minimo=Decimal('0'))

    def clean_saldo_actual(self):
        return _validar_monto_rango(self.cleaned_data.get('saldo_actual'), 'saldo actual', minimo=Decimal('0'))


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
                'maxlength': '80',
            }),
            'usuario': forms.Select(attrs={
                'class': 'form-select',
            }),
            'categoria': forms.Select(attrs={
                'class': 'form-select',
            }),
            'monto_limite': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 350000',
                'type': 'text',
                'inputmode': 'numeric',
                'autocomplete': 'off',
                'maxlength': '12',
                'data-validacion': 'entero-positivo',
                'data-max-digits': '12',
            }),
            'monto_ejecutado': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 120000',
                'type': 'text',
                'inputmode': 'numeric',
                'autocomplete': 'off',
                'maxlength': '12',
                'data-validacion': 'entero-positivo',
                'data-max-digits': '12',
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

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _traducir_selects(self)

    def clean_nombre(self):
        nombre = (self.cleaned_data.get('nombre') or '').strip()
        if len(nombre) < 3:
            raise forms.ValidationError('El nombre del presupuesto debe tener al menos 3 caracteres.')
        if nombre.isdigit():
            raise forms.ValidationError('El nombre del presupuesto no puede contener solo números.')
        return nombre

    def clean_monto_limite(self):
        return _validar_monto_rango(self.cleaned_data.get('monto_limite'), 'monto límite', minimo=Decimal('1'))

    def clean_monto_ejecutado(self):
        return _validar_monto_rango(self.cleaned_data.get('monto_ejecutado'), 'monto ejecutado', minimo=Decimal('0'))

    def clean(self):
        cleaned_data = super().clean()
        fecha_inicio = cleaned_data.get('fecha_inicio')
        fecha_fin = cleaned_data.get('fecha_fin')
        if fecha_inicio and fecha_fin and fecha_fin < fecha_inicio:
            self.add_error('fecha_fin', 'La fecha de término debe ser igual o posterior a la fecha de inicio.')

        monto_limite = cleaned_data.get('monto_limite')
        monto_ejecutado = cleaned_data.get('monto_ejecutado')
        estado = cleaned_data.get('estado')
        if monto_limite is not None and monto_ejecutado is not None and estado:
            if estado == 'EXCEDIDO' and monto_ejecutado <= monto_limite:
                self.add_error(
                    'estado',
                    'No puede marcarse como Excedido si el monto ejecutado no supera el monto límite.',
                )
            elif estado == 'ACTIVO' and monto_ejecutado > monto_limite:
                self.add_error(
                    'estado',
                    'El monto ejecutado supera el límite definido; cambia el estado a Excedido.',
                )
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
            'monto': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 45000',
                'type': 'text',
                'inputmode': 'numeric',
                'autocomplete': 'off',
                'maxlength': '12',
                'data-validacion': 'entero-positivo',
                'data-max-digits': '12',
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
                'maxlength': '200',
            }),
            'es_excepcional': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _traducir_selects(self)
        if not self.instance.pk and not self.initial.get('fecha'):
            hoy = date.today().strftime('%Y-%m-%d')
            self.initial['fecha'] = hoy
            self.fields['fecha'].initial = hoy

    def clean_monto(self):
        return _validar_monto_rango(self.cleaned_data.get('monto'), 'monto de la transacción', minimo=Decimal('1'))

    def clean(self):
        cleaned_data = super().clean()
        tipo_movimiento = cleaned_data.get('tipo_movimiento')
        categoria = cleaned_data.get('categoria')
        if tipo_movimiento and categoria:
            if tipo_movimiento == 'INGRESO' and categoria.tipo == 'GASTO':
                self.add_error(
                    'categoria',
                    'Un movimiento de tipo Ingreso no puede asociarse a una categoría de tipo Gasto.',
                )
            elif tipo_movimiento == 'GASTO' and categoria.tipo == 'INGRESO':
                self.add_error(
                    'categoria',
                    'Un movimiento de tipo Gasto no puede asociarse a una categoría de tipo Ingreso.',
                )
        return cleaned_data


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
                'maxlength': '255',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _traducir_selects(self)
        choices_anterior = [('', '— Sin estado anterior (Registro inicial) —')] + list(
            mod.HistorialAuditoria.ESTADOS_AUDITORIA
        )
        self.fields['estado_anterior'].choices = choices_anterior

    def clean(self):
        cleaned_data = super().clean()
        estado_anterior = cleaned_data.get('estado_anterior')
        estado_nuevo = cleaned_data.get('estado_nuevo')
        if estado_anterior and estado_nuevo and estado_anterior == estado_nuevo:
            self.add_error(
                'estado_nuevo',
                'El estado nuevo debe ser distinto al estado anterior para registrar una auditoría.',
            )
        return cleaned_data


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
                'maxlength': '7',
                'pattern': r'\d{4}-(0[1-9]|1[0-2])',
                'data-validacion': 'periodo',
            }),
            'total_ingresos': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 1500000',
                'type': 'text',
                'inputmode': 'numeric',
                'autocomplete': 'off',
                'maxlength': '12',
                'data-validacion': 'entero-positivo',
                'data-max-digits': '12',
            }),
            'total_gastos': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 650000',
                'type': 'text',
                'inputmode': 'numeric',
                'autocomplete': 'off',
                'maxlength': '12',
                'data-validacion': 'entero-positivo',
                'data-max-digits': '12',
            }),
            'porcentaje_uso_presupuesto': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 72.50',
                'type': 'text',
                'inputmode': 'decimal',
                'autocomplete': 'off',
                'maxlength': '6',
                'data-validacion': 'decimal-positivo',
            }),
            'tendencia': forms.Select(attrs={
                'class': 'form-select',
            }),
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _traducir_selects(self)
        if not self.instance.pk and not self.initial.get('periodo'):
            mes_actual = date.today().strftime('%Y-%m')
            self.initial['periodo'] = mes_actual
            self.fields['periodo'].initial = mes_actual

    def clean_periodo(self):
        periodo = (self.cleaned_data.get('periodo') or '').strip()
        if not REGEX_PERIODO.match(periodo):
            raise forms.ValidationError(
                'El período debe tener el formato AAAA-MM con mes entre 01 y 12 (ej.: 2026-11).'
            )
        return periodo

    def clean_total_ingresos(self):
        return _validar_monto_rango(self.cleaned_data.get('total_ingresos'), 'total de ingresos', minimo=Decimal('0'))

    def clean_total_gastos(self):
        return _validar_monto_rango(self.cleaned_data.get('total_gastos'), 'total de gastos', minimo=Decimal('0'))

    def clean_porcentaje_uso_presupuesto(self):
        valor = self.cleaned_data.get('porcentaje_uso_presupuesto')
        if valor is not None and (valor < Decimal('0') or valor > Decimal('999.99')):
            raise forms.ValidationError('El porcentaje de uso debe estar entre 0 y 999.99%.')
        return valor


class DeshabilitarIndicadorGestionForm(forms.ModelForm):
    class Meta:
        model = mod.IndicadorGestion
        fields = ['habilitado']
        widgets = {
            'habilitado': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }
