import re
from django.core.exceptions import ValidationError


class PasswordComplejidadValidator:
    """
    Validador de complejidad de contraseñas con mensajes específicos por cada
    requisito faltante (longitud, mayúscula, minúscula, número y símbolo).
    """

    def __init__(self, min_length=8):
        self.min_length = min_length

    def validate(self, password, user=None):
        errores = []

        if len(password) < self.min_length:
            faltan = self.min_length - len(password)
            errores.append(
                f'Debe tener al menos {self.min_length} caracteres (te faltan {faltan}).'
            )
        if not re.search(r'[A-Z]', password):
            errores.append('Debe incluir al menos una letra mayúscula (A–Z).')
        if not re.search(r'[a-z]', password):
            errores.append('Debe incluir al menos una letra minúscula (a–z).')
        if not re.search(r'\d', password):
            errores.append('Debe incluir al menos un número (0–9).')
        if not re.search(r'[^A-Za-z0-9\s]', password):
            errores.append(
                'Debe incluir al menos un símbolo especial (ej.: ! @ # $ % & * ? _ -).'
            )

        if errores:
            raise ValidationError(errores)

    def get_help_text(self):
        return (
            f'Tu contraseña debe tener al menos {self.min_length} caracteres e incluir '
            'una mayúscula, una minúscula, un número y un símbolo especial (! @ # $ % & * ?).'
        )
