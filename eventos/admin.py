from django.contrib import admin
from .models import (
    AcreditacionCheckIn,
    Deporte,
    Encuentro,
    Equipo,
    Evento,
    EventoParticipante,
    Participante,
    SancionIncidencia,
    Sede,
)


@admin.register(Deporte)
class DeporteAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'fecha_creacion')
    list_filter = ('fecha_creacion',)
    search_fields = ('nombre', 'descripcion')
    ordering = ('nombre',)


@admin.register(Sede)
class SedeAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'tipo', 'ciudad', 'capacidad', 'disponible', 'fecha_creacion')
    list_filter = ('tipo', 'ciudad', 'disponible')
    search_fields = ('nombre', 'direccion', 'ciudad')
    ordering = ('nombre',)


@admin.register(Equipo)
class EquipoAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'sigla', 'deporte', 'ciudad', 'estado', 'fecha_fundacion', 'fecha_creacion')
    list_filter = ('deporte', 'ciudad', 'estado', 'fecha_creacion')
    search_fields = ('nombre', 'sigla', 'ciudad', 'entrenador')
    ordering = ('nombre',)


@admin.register(Participante)
class ParticipanteAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'apellido', 'email', 'telefono', 'equipo', 'fecha_creacion')
    list_filter = ('equipo', 'fecha_creacion')
    search_fields = ('nombre', 'apellido', 'email')
    ordering = ('apellido', 'nombre')


@admin.register(Evento)
class EventoAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'deporte', 'sede', 'fecha', 'lugar', 'fecha_creacion')
    list_filter = ('deporte', 'sede', 'fecha', 'fecha_creacion')
    search_fields = ('nombre', 'lugar', 'descripcion')
    ordering = ('-fecha',)
    filter_horizontal = ('participantes',)
    date_hierarchy = 'fecha'


@admin.register(EventoParticipante)
class EventoParticipanteAdmin(admin.ModelAdmin):
    list_display = ('id', 'evento', 'participante', 'fecha_inscripcion', 'numero_inscripcion')
    list_filter = ('fecha_inscripcion', 'evento')
    search_fields = ('evento__nombre', 'participante__nombre', 'participante__apellido', 'numero_inscripcion')
    ordering = ('-fecha_inscripcion',)


@admin.register(Encuentro)
class EncuentroAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'evento', 'equipo_local', 'equipo_visitante',
        'marcador_local', 'marcador_visitante', 'sede', 'fecha_hora', 'estado'
    )
    list_filter = ('estado', 'evento', 'sede')
    search_fields = ('evento__nombre', 'equipo_local__nombre', 'equipo_visitante__nombre', 'jornada')
    ordering = ('fecha_hora',)


@admin.register(AcreditacionCheckIn)
class AcreditacionCheckInAdmin(admin.ModelAdmin):
    list_display = ('id', 'codigo_acreditacion', 'participante', 'evento', 'rol', 'estado', 'fecha_checkin')
    list_filter = ('estado', 'rol', 'evento')
    search_fields = ('codigo_acreditacion', 'participante__nombre', 'participante__apellido')
    ordering = ('-fecha_creacion',)


@admin.register(SancionIncidencia)
class SancionIncidenciaAdmin(admin.ModelAdmin):
    list_display = ('id', 'tipo', 'gravedad', 'evento', 'participante', 'equipo', 'estado', 'fecha_incidencia')
    list_filter = ('tipo', 'gravedad', 'estado', 'evento')
    search_fields = ('descripcion', 'participante__nombre', 'equipo__nombre')
    ordering = ('-fecha_incidencia',)
