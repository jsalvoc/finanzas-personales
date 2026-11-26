from django.db import models

str_habilitado = "Habilitado"
str_fecha_creacion = "Fecha Creación"
str_fecha_actualizacion = "Fecha Actualización"
str_codigo = "Código"
str_nombre = "Nombre"
str_descripcion = "Descripción"
str_email = "Email"
str_telefono = "Teléfono"


class PerfilAcceso(models.Model):
    NIVELES_PERMISO = [
        ("TOTAL", "Control Total"),
        ("LECTURA_ESCRITURA", "Lectura y Escritura"),
        ("ESTANDAR", "Estándar"),
        ("SOLO_LECTURA", "Solo Lectura"),
    ]

    codigo = models.CharField(str_codigo, max_length=20, null=False, blank=False)
    nombre = models.CharField(str_nombre, max_length=50, null=False, blank=False)
    descripcion = models.CharField(str_descripcion, max_length=200, null=True, blank=True)
    nivel_permiso = models.CharField(
        "Nivel de Permiso",
        max_length=30,
        choices=NIVELES_PERMISO,
        default="ESTANDAR",
        null=False,
        blank=False,
    )
    habilitado = models.BooleanField(str_habilitado, default=True, null=False)
    created_at = models.DateTimeField(str_fecha_creacion, auto_now_add=True)
    updated_at = models.DateTimeField(str_fecha_actualizacion, auto_now=True)

    class Meta:
        verbose_name = "Perfil de Acceso"
        verbose_name_plural = "Perfiles de Acceso"
        db_table_comment = "Perfiles de acceso y roles de seguridad para usuarios de la plataforma financiera."

    def __str__(self):
        return f"{self.nombre} ({self.get_nivel_permiso_display()})"


class TipoCuenta(models.Model):
    codigo = models.CharField(str_codigo, max_length=15, null=False, blank=False)
    nombre = models.CharField(str_nombre, max_length=50, null=False, blank=False)
    descripcion = models.CharField(str_descripcion, max_length=150, null=True, blank=True)
    habilitado = models.BooleanField(str_habilitado, default=True, null=False)
    created_at = models.DateTimeField(str_fecha_creacion, auto_now_add=True)
    updated_at = models.DateTimeField(str_fecha_actualizacion, auto_now=True)

    class Meta:
        verbose_name = "Tipo de Cuenta"
        verbose_name_plural = "Tipos de Cuenta"
        db_table_comment = "Catálogo de tipos de cuentas financieras (Corriente, Vista, Ahorro, Efectivo, Inversión)."

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class Usuario(models.Model):
    nombre = models.CharField(str_nombre, max_length=150, null=False, blank=False)
    rut = models.CharField("RUT", max_length=12, null=False, blank=False)
    correo = models.EmailField(str_email, null=False, blank=False)
    telefono = models.CharField(str_telefono, max_length=15, null=True, blank=True)
    perfil = models.ForeignKey(PerfilAcceso, on_delete=models.CASCADE, null=False, blank=False)
    habilitado = models.BooleanField(str_habilitado, default=True, null=False)
    created_at = models.DateTimeField(str_fecha_creacion, auto_now_add=True)
    updated_at = models.DateTimeField(str_fecha_actualizacion, auto_now=True)

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"
        db_table_comment = "Usuarios individuales que interactúan con la plataforma realizando operaciones financieras."

    def __str__(self):
        return f"{self.nombre} ({self.rut})"


class Categoria(models.Model):
    TIPOS_CATEGORIA = [
        ("INGRESO", "Ingreso"),
        ("GASTO", "Gasto"),
        ("AHORRO", "Ahorro"),
    ]

    nombre = models.CharField(str_nombre, max_length=50, null=False, blank=False)
    descripcion = models.CharField(str_descripcion, max_length=150, null=True, blank=True)
    tipo = models.CharField(
        "Tipo de Categoría",
        max_length=20,
        choices=TIPOS_CATEGORIA,
        default="GASTO",
        null=False,
        blank=False,
    )
    es_privada = models.BooleanField("Información Privada", default=False, null=False)
    habilitado = models.BooleanField(str_habilitado, default=True, null=False)
    created_at = models.DateTimeField(str_fecha_creacion, auto_now_add=True)
    updated_at = models.DateTimeField(str_fecha_actualizacion, auto_now=True)

    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"
        db_table_comment = "Clasificación de movimientos y presupuestos según tipo (INGRESO, GASTO, AHORRO) y privacidad."

    def __str__(self):
        return f"{self.nombre} ({self.get_tipo_display()})"


class Cuenta(models.Model):
    nombre = models.CharField(str_nombre, max_length=60, null=False, blank=False)
    institucion = models.CharField("Institución Financiera", max_length=60, null=True, blank=True)
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, null=False, blank=False)
    tipo_cuenta = models.ForeignKey(TipoCuenta, on_delete=models.CASCADE, null=False, blank=False)
    saldo_inicial = models.DecimalField("Saldo Inicial", max_digits=12, decimal_places=0, null=False)
    saldo_actual = models.DecimalField("Saldo Actual", max_digits=12, decimal_places=0, default=0, null=False)
    es_privada = models.BooleanField("Cuenta Privada", default=True, null=False)
    habilitado = models.BooleanField(str_habilitado, default=True, null=False)
    created_at = models.DateTimeField(str_fecha_creacion, auto_now_add=True)
    updated_at = models.DateTimeField(str_fecha_actualizacion, auto_now=True)

    class Meta:
        verbose_name = "Cuenta"
        verbose_name_plural = "Cuentas"
        db_table_comment = "Cuentas financieras o billeteras asociadas a un usuario para el control de saldos y movimientos."

    def __str__(self):
        return f"{self.nombre} - {self.usuario.nombre}"


class Presupuesto(models.Model):
    ESTADOS_PRESUPUESTO = [
        ("ACTIVO", "Activo"),
        ("EXCEDIDO", "Excedido"),
        ("PAUSADO", "Pausado"),
        ("CERRADO", "Cerrado"),
    ]

    nombre = models.CharField(str_nombre, max_length=80, null=False, blank=False)
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, null=False, blank=False)
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE, null=False, blank=False)
    monto_limite = models.DecimalField("Monto Límite", max_digits=12, decimal_places=0, null=False)
    monto_ejecutado = models.DecimalField("Monto Ejecutado", max_digits=12, decimal_places=0, default=0, null=False)
    fecha_inicio = models.DateField("Fecha Inicio", null=False)
    fecha_fin = models.DateField("Fecha Fin", null=False)
    estado = models.CharField(
        "Estado Presupuesto",
        max_length=20,
        choices=ESTADOS_PRESUPUESTO,
        default="ACTIVO",
        null=False,
        blank=False,
    )
    habilitado = models.BooleanField(str_habilitado, default=True, null=False)
    created_at = models.DateTimeField(str_fecha_creacion, auto_now_add=True)
    updated_at = models.DateTimeField(str_fecha_actualizacion, auto_now=True)

    class Meta:
        verbose_name = "Presupuesto"
        verbose_name_plural = "Presupuestos"
        db_table_comment = "Planificación de presupuestos por usuario y categoría con seguimiento de monto ejecutado."

    @property
    def porcentaje_ejecucion(self):
        if self.monto_limite and self.monto_limite > 0:
            return round((self.monto_ejecutado / self.monto_limite) * 100, 1)
        return 0

    def __str__(self):
        return f"{self.nombre} - Límite: ${self.monto_limite}"


class Transaccion(models.Model):
    TIPOS_MOVIMIENTO = [
        ("INGRESO", "Ingreso"),
        ("GASTO", "Gasto"),
        ("TRANSFERENCIA", "Transferencia"),
    ]

    ESTADOS_TRANSACCION = [
        ("PENDIENTE", "Pendiente"),
        ("COMPLETADA", "Completada"),
        ("OBSERVADA", "Observada"),
        ("ANULADA", "Anulada"),
    ]

    cuenta = models.ForeignKey(Cuenta, on_delete=models.CASCADE, null=False, blank=False)
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE, null=False, blank=False)
    tipo_movimiento = models.CharField(
        "Tipo de Movimiento",
        max_length=20,
        choices=TIPOS_MOVIMIENTO,
        default="GASTO",
        null=False,
        blank=False,
    )
    monto = models.DecimalField("Monto Transacción", max_digits=12, decimal_places=0, null=False)
    fecha = models.DateField("Fecha Transacción", null=False)
    descripcion = models.CharField(str_descripcion, max_length=200, null=True, blank=True)
    estado = models.CharField(
        "Estado Transacción",
        max_length=20,
        choices=ESTADOS_TRANSACCION,
        default="COMPLETADA",
        null=False,
        blank=False,
    )
    es_excepcional = models.BooleanField("Situación Excepcional", default=False, null=False)
    habilitado = models.BooleanField(str_habilitado, default=True, null=False)
    created_at = models.DateTimeField(str_fecha_creacion, auto_now_add=True)
    updated_at = models.DateTimeField(str_fecha_actualizacion, auto_now=True)

    class Meta:
        verbose_name = "Transacción"
        verbose_name_plural = "Transacciones"
        db_table_comment = "Registro histórico de transacciones financieras que afectan el estado de las cuentas."

    def __str__(self):
        return f"TX #{self.id} - {self.get_tipo_movimiento_display()}: ${self.monto} ({self.get_estado_display()})"


class HistorialAuditoria(models.Model):
    ESTADOS_AUDITORIA = [
        ("PENDIENTE", "Pendiente"),
        ("COMPLETADA", "Completada"),
        ("OBSERVADA", "Observada"),
        ("ANULADA", "Anulada"),
    ]

    transaccion = models.ForeignKey(Transaccion, on_delete=models.CASCADE, null=False, blank=False)
    usuario_responsable = models.ForeignKey(Usuario, on_delete=models.CASCADE, null=False, blank=False)
    estado_anterior = models.CharField(
        "Estado Anterior",
        max_length=20,
        choices=ESTADOS_AUDITORIA,
        null=True,
        blank=True,
    )
    estado_nuevo = models.CharField(
        "Estado Nuevo",
        max_length=20,
        choices=ESTADOS_AUDITORIA,
        null=False,
        blank=False,
    )
    motivo = models.CharField("Motivo del Cambio", max_length=255, null=True, blank=True)
    fecha_cambio = models.DateTimeField("Fecha de Auditoría", auto_now_add=True)
    habilitado = models.BooleanField(str_habilitado, default=True, null=False)

    class Meta:
        verbose_name = "Historial de Auditoría"
        verbose_name_plural = "Historiales de Auditoría"
        db_table_comment = "Registro de auditoría y trazabilidad ante cambios de estado en las transacciones."

    def __str__(self):
        return f"Auditoría TX #{self.transaccion.id}: {self.estado_anterior or 'INICIAL'} -> {self.estado_nuevo}"


class IndicadorGestion(models.Model):
    TENDENCIAS = [
        ("POSITIVA", "Positiva / Ahorro"),
        ("ESTABLE", "Estable"),
        ("ALERTA", "En Alerta"),
        ("NEGATIVA", "Negativa / Déficit"),
    ]

    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, null=False, blank=False)
    periodo = models.CharField("Período (AAAA-MM)", max_length=15, null=False, blank=False)
    total_ingresos = models.DecimalField("Total Ingresos", max_digits=12, decimal_places=0, default=0, null=False)
    total_gastos = models.DecimalField("Total Gastos", max_digits=12, decimal_places=0, default=0, null=False)
    porcentaje_uso_presupuesto = models.DecimalField(
        "Uso de Presupuesto (%)", max_digits=5, decimal_places=2, default=0, null=False
    )
    tendencia = models.CharField(
        "Tendencia de Comportamiento",
        max_length=30,
        choices=TENDENCIAS,
        default="ESTABLE",
        null=False,
        blank=False,
    )
    habilitado = models.BooleanField(str_habilitado, default=True, null=False)
    created_at = models.DateTimeField(str_fecha_creacion, auto_now_add=True)
    updated_at = models.DateTimeField(str_fecha_actualizacion, auto_now=True)

    class Meta:
        verbose_name = "Indicador de Gestión"
        verbose_name_plural = "Indicadores de Gestión"
        db_table_comment = "Indicadores de gestión para analizar tendencias, utilización de recursos y comportamiento."

    @property
    def balance_neto(self):
        return (self.total_ingresos or 0) - (self.total_gastos or 0)

    def __str__(self):
        return f"Indicador {self.periodo} - {self.usuario.nombre}"
