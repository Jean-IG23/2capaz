from django.db import models
from django.core.validators import EmailValidator
from django.utils import timezone


class Deporte(models.Model):
    """Modelo para representar un deporte"""
    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")

    class Meta:
        verbose_name = "Deporte"
        verbose_name_plural = "Deportes"
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Sede(models.Model):
    """Modelo para representar una sede o escenario deportivo"""
    TIPO_CHOICES = [
        ('ESTADIO', 'Estadio'),
        ('COLISEO', 'Coliseo'),
        ('CANCHA', 'Cancha'),
        ('PISTA', 'Pista Atlética'),
        ('PISCINA', 'Complejo Acuático'),
        ('POLIDEPORTIVO', 'Polideportivo'),
        ('OTRO', 'Otro'),
    ]

    nombre = models.CharField(max_length=150, unique=True, verbose_name="Nombre del Escenario")
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default='POLIDEPORTIVO', verbose_name="Tipo")
    direccion = models.CharField(max_length=250, verbose_name="Dirección")
    ciudad = models.CharField(max_length=100, verbose_name="Ciudad")
    capacidad = models.PositiveIntegerField(default=100, verbose_name="Capacidad de Aforo")
    disponible = models.BooleanField(default=True, verbose_name="Disponible")
    observaciones = models.TextField(blank=True, null=True, verbose_name="Observaciones")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")

    class Meta:
        verbose_name = "Sede"
        verbose_name_plural = "Sedes y Escenarios"
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} ({self.ciudad})"


class Equipo(models.Model):
    """Modelo para representar un equipo o club deportivo"""
    ESTADO_CHOICES = [
        ('ACTIVO', 'Activo'),
        ('SUSPENDIDO', 'Suspendido'),
        ('INACTIVO', 'Inactivo'),
    ]

    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre")
    sigla = models.CharField(max_length=15, blank=True, null=True, verbose_name="Sigla / Código")
    deporte = models.ForeignKey(
        Deporte,
        on_delete=models.CASCADE,
        related_name='equipos',
        verbose_name="Deporte"
    )
    ciudad = models.CharField(max_length=100, verbose_name="Ciudad")
    entrenador = models.CharField(max_length=120, blank=True, null=True, verbose_name="Entrenador / DT")
    fecha_fundacion = models.DateField(blank=True, null=True, verbose_name="Fecha de Fundación")
    estado = models.CharField(max_length=15, choices=ESTADO_CHOICES, default='ACTIVO', verbose_name="Estado")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")

    class Meta:
        verbose_name = "Equipo"
        verbose_name_plural = "Equipos"
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} ({self.deporte.nombre})"


class Participante(models.Model):
    """Modelo para representar un participante"""
    nombre = models.CharField(max_length=100, verbose_name="Nombre")
    apellido = models.CharField(max_length=100, verbose_name="Apellido")
    email = models.EmailField(unique=True, validators=[EmailValidator()], verbose_name="Email")
    telefono = models.CharField(max_length=20, blank=True, null=True, verbose_name="Teléfono")
    equipo = models.ForeignKey(
        Equipo,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='miembros',
        verbose_name="Equipo / Club"
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")

    class Meta:
        verbose_name = "Participante"
        verbose_name_plural = "Participantes"
        ordering = ['apellido', 'nombre']

    def __str__(self):
        return f"{self.nombre} {self.apellido}"

    @property
    def nombre_completo(self):
        return f"{self.nombre} {self.apellido}"


class Evento(models.Model):
    """Modelo para representar un evento deportivo"""
    nombre = models.CharField(max_length=200, verbose_name="Nombre")
    deporte = models.ForeignKey(
        Deporte,
        on_delete=models.CASCADE,
        related_name='eventos',
        verbose_name="Deporte"
    )
    sede = models.ForeignKey(
        Sede,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='eventos',
        verbose_name="Sede Principal"
    )
    fecha = models.DateTimeField(verbose_name="Fecha del Evento")
    lugar = models.CharField(max_length=200, verbose_name="Lugar")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    participantes = models.ManyToManyField(
        Participante,
        through='EventoParticipante',
        related_name='eventos',
        verbose_name="Participantes"
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")

    class Meta:
        verbose_name = "Evento"
        verbose_name_plural = "Eventos"
        ordering = ['-fecha']

    def __str__(self):
        return f"{self.nombre} - {self.deporte.nombre}"


class EventoParticipante(models.Model):
    """Modelo intermedio para la relación Many-to-Many entre Evento y Participante"""
    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, verbose_name="Evento")
    participante = models.ForeignKey(Participante, on_delete=models.CASCADE, verbose_name="Participante")
    fecha_inscripcion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Inscripción")
    numero_inscripcion = models.CharField(max_length=50, blank=True, null=True, verbose_name="Número de Inscripción")

    class Meta:
        verbose_name = "Inscripción"
        verbose_name_plural = "Inscripciones"
        unique_together = ['evento', 'participante']
        ordering = ['-fecha_inscripcion']

    def __str__(self):
        return f"{self.participante.nombre_completo} - {self.evento.nombre}"


class Encuentro(models.Model):
    """Modelo para representar un encuentro deportivo programado en el calendario"""
    ESTADO_CHOICES = [
        ('PROGRAMADO', 'Programado'),
        ('EN_CURSO', 'En Curso'),
        ('FINALIZADO', 'Finalizado'),
        ('APLAZADO', 'Aplazado'),
        ('CANCELADO', 'Cancelado'),
    ]

    evento = models.ForeignKey(
        Evento,
        on_delete=models.CASCADE,
        related_name='encuentros',
        verbose_name="Evento"
    )
    sede = models.ForeignKey(
        Sede,
        on_delete=models.PROTECT,
        related_name='encuentros',
        verbose_name="Sede / Escenario"
    )
    equipo_local = models.ForeignKey(
        Equipo,
        on_delete=models.CASCADE,
        related_name='encuentros_local',
        verbose_name="Equipo Local"
    )
    equipo_visitante = models.ForeignKey(
        Equipo,
        on_delete=models.CASCADE,
        related_name='encuentros_visitante',
        verbose_name="Equipo Visitante"
    )
    fecha_hora = models.DateTimeField(verbose_name="Fecha y Hora")
    duracion_minutos = models.PositiveIntegerField(default=90, verbose_name="Duración (minutos)")
    jornada = models.CharField(max_length=50, blank=True, null=True, verbose_name="Jornada / Fase")
    estado = models.CharField(max_length=15, choices=ESTADO_CHOICES, default='PROGRAMADO', verbose_name="Estado")
    marcador_local = models.PositiveIntegerField(default=0, verbose_name="Marcador Local")
    marcador_visitante = models.PositiveIntegerField(default=0, verbose_name="Marcador Visitante")
    observaciones = models.TextField(blank=True, null=True, verbose_name="Observaciones")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")

    class Meta:
        verbose_name = "Encuentro"
        verbose_name_plural = "Encuentros"
        ordering = ['fecha_hora']

    def __str__(self):
        return f"{self.equipo_local.nombre} vs {self.equipo_visitante.nombre} ({self.evento.nombre})"


class AcreditacionCheckIn(models.Model):
    """Modelo para control de asistencia y acreditación (Check-in)"""
    ROL_CHOICES = [
        ('DEPORTISTA', 'Deportista'),
        ('ENTRENADOR', 'Entrenador'),
        ('ARBITRO', 'Árbitro'),
        ('STAFF', 'Staff / Organización'),
        ('PRENSA', 'Prensa'),
    ]

    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente'),
        ('ACREDITADO', 'Acreditado'),
        ('CHECK_IN', 'Check-in Realizado'),
        ('AUSENTE', 'Ausente'),
        ('RECHAZADO', 'Rechazado'),
    ]

    evento = models.ForeignKey(
        Evento,
        on_delete=models.CASCADE,
        related_name='acreditaciones',
        verbose_name="Evento"
    )
    participante = models.ForeignKey(
        Participante,
        on_delete=models.CASCADE,
        related_name='acreditaciones',
        verbose_name="Participante"
    )
    equipo = models.ForeignKey(
        Equipo,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='acreditaciones',
        verbose_name="Equipo / Club"
    )
    encuentro = models.ForeignKey(
        Encuentro,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='acreditaciones',
        verbose_name="Encuentro (Opcional)"
    )
    codigo_acreditacion = models.CharField(
        max_length=40,
        unique=True,
        verbose_name="Código de Acreditación"
    )
    rol = models.CharField(max_length=20, choices=ROL_CHOICES, default='DEPORTISTA', verbose_name="Rol")
    estado = models.CharField(max_length=15, choices=ESTADO_CHOICES, default='PENDIENTE', verbose_name="Estado")
    fecha_checkin = models.DateTimeField(blank=True, null=True, verbose_name="Fecha y Hora de Check-in")
    observaciones = models.TextField(blank=True, null=True, verbose_name="Observaciones")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")

    class Meta:
        verbose_name = "Acreditación / Check-in"
        verbose_name_plural = "Acreditaciones y Check-in"
        ordering = ['-fecha_creacion']

    def __str__(self):
        return f"{self.codigo_acreditacion} - {self.participante.nombre_completo} ({self.get_estado_display()})"


class SancionIncidencia(models.Model):
    """Modelo para gestión de sanciones e incidencias disciplinarias"""
    TIPO_CHOICES = [
        ('AMONESTACION', 'Amonestación'),
        ('TARJETA_AMARILLA', 'Tarjeta Amarilla'),
        ('TARJETA_ROJA', 'Tarjeta Roja'),
        ('SUSPENSION', 'Suspensión Temporal'),
        ('MULTA', 'Multa Administrativa'),
        ('INCIDENCIA_TECNICA', 'Incidencia Técnica / Disciplinaria'),
        ('EXPULSION', 'Expulsión del Torneo'),
    ]

    GRAVEDAD_CHOICES = [
        ('LEVE', 'Leve'),
        ('MODERADA', 'Moderada'),
        ('GRAVE', 'Grave'),
        ('MUY_GRAVE', 'Muy Grave'),
    ]

    ESTADO_CHOICES = [
        ('ACTIVA', 'Activa'),
        ('CUMPLIDA', 'Cumplida'),
        ('APELADA', 'En Apelación'),
        ('ANULADA', 'Anulada'),
    ]

    evento = models.ForeignKey(
        Evento,
        on_delete=models.CASCADE,
        related_name='sanciones',
        verbose_name="Evento"
    )
    encuentro = models.ForeignKey(
        Encuentro,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sanciones',
        verbose_name="Encuentro (Opcional)"
    )
    participante = models.ForeignKey(
        Participante,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sanciones',
        verbose_name="Participante"
    )
    equipo = models.ForeignKey(
        Equipo,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sanciones',
        verbose_name="Equipo / Club"
    )
    tipo = models.CharField(max_length=25, choices=TIPO_CHOICES, default='AMONESTACION', verbose_name="Tipo")
    gravedad = models.CharField(max_length=15, choices=GRAVEDAD_CHOICES, default='LEVE', verbose_name="Gravedad")
    descripcion = models.TextField(verbose_name="Descripción de la Incidencia / Sanción")
    fecha_incidencia = models.DateTimeField(default=timezone.now, verbose_name="Fecha de Incidencia")
    fecha_fin_suspension = models.DateField(blank=True, null=True, verbose_name="Fin de Suspensión")
    estado = models.CharField(max_length=15, choices=ESTADO_CHOICES, default='ACTIVA', verbose_name="Estado")
    resolucion = models.TextField(blank=True, null=True, verbose_name="Resolución / Seguimiento")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")

    class Meta:
        verbose_name = "Sanción / Incidencia"
        verbose_name_plural = "Sanciones e Incidencias"
        ordering = ['-fecha_incidencia']

    def __str__(self):
        sujeto = self.participante.nombre_completo if self.participante else (
            self.equipo.nombre if self.equipo else "General"
        )
        return f"{self.get_tipo_display()} - {sujeto} ({self.evento.nombre})"
