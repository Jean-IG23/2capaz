from datetime import timedelta
from typing import Optional
from django.db.models import Count, Q, QuerySet
from django.utils import timezone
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


class DeporteRepository:
    """Repositorio para operaciones de acceso a datos de Deporte"""

    @staticmethod
    def get_all() -> QuerySet[Deporte]:
        """Obtener todos los deportes"""
        return Deporte.objects.all()

    @staticmethod
    def get_by_id(deporte_id: int) -> Optional[Deporte]:
        """Obtener un deporte por su ID"""
        try:
            return Deporte.objects.get(pk=deporte_id)
        except Deporte.DoesNotExist:
            return None

    @staticmethod
    def get_by_nombre(nombre: str) -> Optional[Deporte]:
        """Obtener un deporte por su nombre"""
        try:
            return Deporte.objects.get(nombre=nombre)
        except Deporte.DoesNotExist:
            return None

    @staticmethod
    def create(nombre: str, descripcion: str = None) -> Deporte:
        """Crear un nuevo deporte"""
        return Deporte.objects.create(nombre=nombre, descripcion=descripcion)

    @staticmethod
    def update(deporte: Deporte, nombre: str = None, descripcion: str = None) -> Deporte:
        """Actualizar un deporte existente"""
        if nombre:
            deporte.nombre = nombre
        if descripcion is not None:
            deporte.descripcion = descripcion
        deporte.save()
        return deporte

    @staticmethod
    def delete(deporte_id: int) -> bool:
        """Eliminar un deporte por su ID"""
        try:
            deporte = Deporte.objects.get(pk=deporte_id)
            deporte.delete()
            return True
        except Deporte.DoesNotExist:
            return False


class SedeRepository:
    """Repositorio para operaciones de acceso a datos de Sede / Escenario deportivo"""

    @staticmethod
    def get_all() -> QuerySet[Sede]:
        """Obtener todas las sedes"""
        return Sede.objects.all()

    @staticmethod
    def get_disponibles() -> QuerySet[Sede]:
        """Obtener sedes disponibles"""
        return Sede.objects.filter(disponible=True)

    @staticmethod
    def get_by_id(sede_id: int) -> Optional[Sede]:
        """Obtener una sede por su ID"""
        try:
            return Sede.objects.get(pk=sede_id)
        except Sede.DoesNotExist:
            return None

    @staticmethod
    def get_by_nombre(nombre: str) -> Optional[Sede]:
        """Obtener una sede por su nombre"""
        try:
            return Sede.objects.get(nombre=nombre)
        except Sede.DoesNotExist:
            return None

    @staticmethod
    def create(
        nombre: str,
        tipo: str,
        direccion: str,
        ciudad: str,
        capacidad: int = 100,
        disponible: bool = True,
        observaciones: str = None,
    ) -> Sede:
        """Crear una nueva sede"""
        return Sede.objects.create(
            nombre=nombre,
            tipo=tipo,
            direccion=direccion,
            ciudad=ciudad,
            capacidad=capacidad,
            disponible=disponible,
            observaciones=observaciones,
        )

    @staticmethod
    def update(
        sede: Sede,
        nombre: str = None,
        tipo: str = None,
        direccion: str = None,
        ciudad: str = None,
        capacidad: int = None,
        disponible: bool = None,
        observaciones: str = None,
    ) -> Sede:
        """Actualizar una sede existente"""
        if nombre:
            sede.nombre = nombre
        if tipo:
            sede.tipo = tipo
        if direccion:
            sede.direccion = direccion
        if ciudad:
            sede.ciudad = ciudad
        if capacidad is not None:
            sede.capacidad = capacidad
        if disponible is not None:
            sede.disponible = disponible
        if observaciones is not None:
            sede.observaciones = observaciones
        sede.save()
        return sede

    @staticmethod
    def delete(sede_id: int) -> bool:
        """Eliminar una sede por su ID"""
        try:
            sede = Sede.objects.get(pk=sede_id)
            sede.delete()
            return True
        except Sede.DoesNotExist:
            return False


class EquipoRepository:
    """Repositorio para operaciones de acceso a datos de Equipo / Club"""

    @staticmethod
    def get_all() -> QuerySet[Equipo]:
        """Obtener todos los equipos"""
        return Equipo.objects.select_related('deporte').all()

    @staticmethod
    def get_by_id(equipo_id: int) -> Optional[Equipo]:
        """Obtener un equipo por su ID"""
        try:
            return Equipo.objects.select_related('deporte').prefetch_related('miembros').get(pk=equipo_id)
        except Equipo.DoesNotExist:
            return None

    @staticmethod
    def get_by_nombre(nombre: str) -> Optional[Equipo]:
        """Obtener un equipo por su nombre"""
        try:
            return Equipo.objects.select_related('deporte').get(nombre=nombre)
        except Equipo.DoesNotExist:
            return None

    @staticmethod
    def get_by_deporte(deporte_id: int) -> QuerySet[Equipo]:
        """Obtener equipos filtrados por deporte"""
        return Equipo.objects.filter(deporte_id=deporte_id).select_related('deporte')

    @staticmethod
    def get_activos() -> QuerySet[Equipo]:
        """Obtener equipos en estado activo"""
        return Equipo.objects.filter(estado='ACTIVO').select_related('deporte')

    @staticmethod
    def create(
        nombre: str,
        deporte_id: int,
        ciudad: str,
        fecha_fundacion=None,
        sigla: str = None,
        entrenador: str = None,
        estado: str = 'ACTIVO',
    ) -> Equipo:
        """Crear un nuevo equipo"""
        return Equipo.objects.create(
            nombre=nombre,
            sigla=sigla,
            deporte_id=deporte_id,
            ciudad=ciudad,
            entrenador=entrenador,
            fecha_fundacion=fecha_fundacion,
            estado=estado,
        )

    @staticmethod
    def update(
        equipo: Equipo,
        nombre: str = None,
        deporte_id: int = None,
        ciudad: str = None,
        fecha_fundacion=None,
        sigla: str = None,
        entrenador: str = None,
        estado: str = None,
    ) -> Equipo:
        """Actualizar un equipo existente"""
        if nombre:
            equipo.nombre = nombre
        if deporte_id:
            equipo.deporte_id = deporte_id
        if ciudad:
            equipo.ciudad = ciudad
        if fecha_fundacion is not None:
            equipo.fecha_fundacion = fecha_fundacion
        if sigla is not None:
            equipo.sigla = sigla
        if entrenador is not None:
            equipo.entrenador = entrenador
        if estado:
            equipo.estado = estado
        equipo.save()
        return equipo

    @staticmethod
    def delete(equipo_id: int) -> bool:
        """Eliminar un equipo por su ID"""
        try:
            equipo = Equipo.objects.get(pk=equipo_id)
            equipo.delete()
            return True
        except Equipo.DoesNotExist:
            return False


class ParticipanteRepository:
    """Repositorio para operaciones de acceso a datos de Participante"""

    @staticmethod
    def get_all() -> QuerySet[Participante]:
        """Obtener todos los participantes"""
        return Participante.objects.select_related('equipo').all()

    @staticmethod
    def get_by_id(participante_id: int) -> Optional[Participante]:
        """Obtener un participante por su ID"""
        try:
            return Participante.objects.select_related('equipo').get(pk=participante_id)
        except Participante.DoesNotExist:
            return None

    @staticmethod
    def get_by_email(email: str) -> Optional[Participante]:
        """Obtener un participante por su email"""
        try:
            return Participante.objects.get(email=email)
        except Participante.DoesNotExist:
            return None

    @staticmethod
    def create(
        nombre: str,
        apellido: str,
        email: str,
        telefono: str = None,
        equipo_id: int = None,
    ) -> Participante:
        """Crear un nuevo participante"""
        return Participante.objects.create(
            nombre=nombre,
            apellido=apellido,
            email=email,
            telefono=telefono,
            equipo_id=equipo_id,
        )

    @staticmethod
    def update(
        participante: Participante,
        nombre: str = None,
        apellido: str = None,
        email: str = None,
        telefono: str = None,
        equipo_id: int = None,
        actualizar_equipo: bool = False,
    ) -> Participante:
        """Actualizar un participante existente"""
        if nombre:
            participante.nombre = nombre
        if apellido:
            participante.apellido = apellido
        if email:
            participante.email = email
        if telefono is not None:
            participante.telefono = telefono
        if actualizar_equipo:
            participante.equipo_id = equipo_id
        participante.save()
        return participante

    @staticmethod
    def delete(participante_id: int) -> bool:
        """Eliminar un participante por su ID"""
        try:
            participante = Participante.objects.get(pk=participante_id)
            participante.delete()
            return True
        except Participante.DoesNotExist:
            return False


class EventoRepository:
    """Repositorio para operaciones de acceso a datos de Evento"""

    @staticmethod
    def get_all() -> QuerySet[Evento]:
        """Obtener todos los eventos"""
        return Evento.objects.select_related('deporte', 'sede').prefetch_related('participantes').all()

    @staticmethod
    def get_by_id(evento_id: int) -> Optional[Evento]:
        """Obtener un evento por su ID"""
        try:
            return Evento.objects.select_related('deporte', 'sede').prefetch_related('participantes').get(pk=evento_id)
        except Evento.DoesNotExist:
            return None

    @staticmethod
    def get_by_deporte(deporte_id: int) -> QuerySet[Evento]:
        """Obtener eventos filtrados por deporte"""
        return Evento.objects.filter(deporte_id=deporte_id).select_related('deporte', 'sede')

    @staticmethod
    def get_futuros() -> QuerySet[Evento]:
        """Obtener eventos futuros"""
        return Evento.objects.filter(fecha__gte=timezone.now()).select_related('deporte', 'sede')

    @staticmethod
    def get_pasados() -> QuerySet[Evento]:
        """Obtener eventos pasados"""
        return Evento.objects.filter(fecha__lt=timezone.now()).select_related('deporte', 'sede')

    @staticmethod
    def create(
        nombre: str,
        deporte_id: int,
        fecha,
        lugar: str,
        descripcion: str = None,
        sede_id: int = None,
    ) -> Evento:
        """Crear un nuevo evento"""
        return Evento.objects.create(
            nombre=nombre,
            deporte_id=deporte_id,
            sede_id=sede_id,
            fecha=fecha,
            lugar=lugar,
            descripcion=descripcion,
        )

    @staticmethod
    def update(
        evento: Evento,
        nombre: str = None,
        deporte_id: int = None,
        fecha=None,
        lugar: str = None,
        descripcion: str = None,
        sede_id: int = None,
        actualizar_sede: bool = False,
    ) -> Evento:
        """Actualizar un evento existente"""
        if nombre:
            evento.nombre = nombre
        if deporte_id:
            evento.deporte_id = deporte_id
        if fecha:
            evento.fecha = fecha
        if lugar:
            evento.lugar = lugar
        if descripcion is not None:
            evento.descripcion = descripcion
        if actualizar_sede:
            evento.sede_id = sede_id
        evento.save()
        return evento

    @staticmethod
    def delete(evento_id: int) -> bool:
        """Eliminar un evento por su ID"""
        try:
            evento = Evento.objects.get(pk=evento_id)
            evento.delete()
            return True
        except Evento.DoesNotExist:
            return False

    @staticmethod
    def agregar_participante(evento_id: int, participante_id: int, numero_inscripcion: str = None) -> EventoParticipante:
        """Agregar un participante a un evento"""
        evento = Evento.objects.get(pk=evento_id)
        participante = Participante.objects.get(pk=participante_id)
        return EventoParticipante.objects.create(
            evento=evento,
            participante=participante,
            numero_inscripcion=numero_inscripcion
        )

    @staticmethod
    def remover_participante(evento_id: int, participante_id: int) -> bool:
        """Remover un participante de un evento"""
        try:
            inscripcion = EventoParticipante.objects.get(evento_id=evento_id, participante_id=participante_id)
            inscripcion.delete()
            return True
        except EventoParticipante.DoesNotExist:
            return False


class EncuentroRepository:
    """Repositorio para operaciones de acceso a datos de Encuentro (Calendario)"""

    @staticmethod
    def get_all() -> QuerySet[Encuentro]:
        """Obtener todos los encuentros ordenados por fecha"""
        return Encuentro.objects.select_related(
            'evento', 'evento__deporte', 'sede', 'equipo_local', 'equipo_visitante'
        ).all()

    @staticmethod
    def get_by_id(encuentro_id: int) -> Optional[Encuentro]:
        """Obtener un encuentro por su ID"""
        try:
            return Encuentro.objects.select_related(
                'evento', 'evento__deporte', 'sede', 'equipo_local', 'equipo_visitante'
            ).get(pk=encuentro_id)
        except Encuentro.DoesNotExist:
            return None

    @staticmethod
    def get_filtrados(evento_id: int = None, sede_id: int = None, estado: str = None) -> QuerySet[Encuentro]:
        """Obtener encuentros aplicando filtros opcionales"""
        qs = EncuentroRepository.get_all()
        if evento_id:
            qs = qs.filter(evento_id=evento_id)
        if sede_id:
            qs = qs.filter(sede_id=sede_id)
        if estado:
            qs = qs.filter(estado=estado)
        return qs

    @staticmethod
    def get_by_sede(sede_id: int) -> QuerySet[Encuentro]:
        """Obtener encuentros asociados a una sede"""
        return Encuentro.objects.filter(sede_id=sede_id)

    @staticmethod
    def get_by_equipo(equipo_id: int) -> QuerySet[Encuentro]:
        """Obtener encuentros en los que participa un equipo"""
        return Encuentro.objects.filter(
            Q(equipo_local_id=equipo_id) | Q(equipo_visitante_id=equipo_id)
        ).select_related('evento', 'sede', 'equipo_local', 'equipo_visitante')

    @staticmethod
    def get_conflictos_sede(
        sede_id: int,
        fecha_hora,
        duracion_minutos: int = 90,
        excluir_id: int = None,
    ) -> QuerySet[Encuentro]:
        """Buscar encuentros no cancelados en la misma sede que se solapen en horario"""
        inicio_nuevo = fecha_hora
        fin_nuevo = fecha_hora + timedelta(minutes=duracion_minutos)
        qs = Encuentro.objects.filter(sede_id=sede_id).exclude(estado='CANCELADO')
        if excluir_id:
            qs = qs.exclude(pk=excluir_id)
        conflictos_ids = []
        for enc in qs:
            fin_existente = enc.fecha_hora + timedelta(minutes=enc.duracion_minutos)
            if inicio_nuevo < fin_existente and fin_nuevo > enc.fecha_hora:
                conflictos_ids.append(enc.id)
        return Encuentro.objects.filter(id__in=conflictos_ids)

    @staticmethod
    def create(
        evento_id: int,
        sede_id: int,
        equipo_local_id: int,
        equipo_visitante_id: int,
        fecha_hora,
        duracion_minutos: int = 90,
        jornada: str = None,
        estado: str = 'PROGRAMADO',
        observaciones: str = None,
    ) -> Encuentro:
        """Crear un nuevo encuentro"""
        return Encuentro.objects.create(
            evento_id=evento_id,
            sede_id=sede_id,
            equipo_local_id=equipo_local_id,
            equipo_visitante_id=equipo_visitante_id,
            fecha_hora=fecha_hora,
            duracion_minutos=duracion_minutos,
            jornada=jornada,
            estado=estado,
            observaciones=observaciones,
        )

    @staticmethod
    def update(encuentro: Encuentro, **kwargs) -> Encuentro:
        """Actualizar un encuentro existente"""
        for field, value in kwargs.items():
            if value is not None:
                setattr(encuentro, field, value)
        encuentro.save()
        return encuentro

    @staticmethod
    def delete(encuentro_id: int) -> bool:
        """Eliminar un encuentro por su ID"""
        try:
            encuentro = Encuentro.objects.get(pk=encuentro_id)
            encuentro.delete()
            return True
        except Encuentro.DoesNotExist:
            return False


class AcreditacionRepository:
    """Repositorio para operaciones de acceso a datos de AcreditacionCheckIn"""

    @staticmethod
    def get_all() -> QuerySet[AcreditacionCheckIn]:
        """Obtener todas las acreditaciones"""
        return AcreditacionCheckIn.objects.select_related(
            'evento', 'participante', 'equipo', 'encuentro'
        ).all()

    @staticmethod
    def get_by_id(acreditacion_id: int) -> Optional[AcreditacionCheckIn]:
        """Obtener una acreditación por su ID"""
        try:
            return AcreditacionCheckIn.objects.select_related(
                'evento', 'participante', 'equipo', 'encuentro'
            ).get(pk=acreditacion_id)
        except AcreditacionCheckIn.DoesNotExist:
            return None

    @staticmethod
    def get_by_codigo(codigo: str) -> Optional[AcreditacionCheckIn]:
        """Obtener una acreditación por su código"""
        try:
            return AcreditacionCheckIn.objects.select_related(
                'evento', 'participante', 'equipo', 'encuentro'
            ).get(codigo_acreditacion=codigo)
        except AcreditacionCheckIn.DoesNotExist:
            return None

    @staticmethod
    def get_filtradas(evento_id: int = None, estado: str = None) -> QuerySet[AcreditacionCheckIn]:
        """Obtener acreditaciones filtradas por evento o estado"""
        qs = AcreditacionRepository.get_all()
        if evento_id:
            qs = qs.filter(evento_id=evento_id)
        if estado:
            qs = qs.filter(estado=estado)
        return qs

    @staticmethod
    def existe_duplicado(
        evento_id: int,
        participante_id: int,
        encuentro_id: int = None,
        excluir_id: int = None,
    ) -> bool:
        """Verificar si ya existe acreditación para participante en evento/encuentro"""
        qs = AcreditacionCheckIn.objects.filter(
            evento_id=evento_id,
            participante_id=participante_id,
            encuentro_id=encuentro_id,
        )
        if excluir_id:
            qs = qs.exclude(pk=excluir_id)
        return qs.exists()

    @staticmethod
    def create(
        evento_id: int,
        participante_id: int,
        codigo_acreditacion: str,
        rol: str = 'DEPORTISTA',
        estado: str = 'ACREDITADO',
        equipo_id: int = None,
        encuentro_id: int = None,
        observaciones: str = None,
    ) -> AcreditacionCheckIn:
        """Crear una nueva acreditación"""
        return AcreditacionCheckIn.objects.create(
            evento_id=evento_id,
            participante_id=participante_id,
            equipo_id=equipo_id,
            encuentro_id=encuentro_id,
            codigo_acreditacion=codigo_acreditacion,
            rol=rol,
            estado=estado,
            observaciones=observaciones,
        )

    @staticmethod
    def update(acreditacion: AcreditacionCheckIn, **kwargs) -> AcreditacionCheckIn:
        """Actualizar una acreditación"""
        for field, value in kwargs.items():
            if value is not None:
                setattr(acreditacion, field, value)
        acreditacion.save()
        return acreditacion

    @staticmethod
    def registrar_checkin(acreditacion: AcreditacionCheckIn, observaciones: str = None) -> AcreditacionCheckIn:
        """Marcar asistencia / check-in realizado"""
        acreditacion.estado = 'CHECK_IN'
        acreditacion.fecha_checkin = timezone.now()
        if observaciones:
            acreditacion.observaciones = observaciones
        acreditacion.save()
        return acreditacion

    @staticmethod
    def delete(acreditacion_id: int) -> bool:
        """Eliminar una acreditación por su ID"""
        try:
            acreditacion = AcreditacionCheckIn.objects.get(pk=acreditacion_id)
            acreditacion.delete()
            return True
        except AcreditacionCheckIn.DoesNotExist:
            return False


class SancionRepository:
    """Repositorio para operaciones de acceso a datos de SancionIncidencia"""

    @staticmethod
    def get_all() -> QuerySet[SancionIncidencia]:
        """Obtener todas las sanciones e incidencias"""
        return SancionIncidencia.objects.select_related(
            'evento', 'encuentro', 'participante', 'equipo'
        ).all()

    @staticmethod
    def get_by_id(sancion_id: int) -> Optional[SancionIncidencia]:
        """Obtener una sanción por su ID"""
        try:
            return SancionIncidencia.objects.select_related(
                'evento', 'encuentro', 'participante', 'equipo'
            ).get(pk=sancion_id)
        except SancionIncidencia.DoesNotExist:
            return None

    @staticmethod
    def get_filtradas(evento_id: int = None, estado: str = None, gravedad: str = None) -> QuerySet[SancionIncidencia]:
        """Obtener sanciones filtradas"""
        qs = SancionRepository.get_all()
        if evento_id:
            qs = qs.filter(evento_id=evento_id)
        if estado:
            qs = qs.filter(estado=estado)
        if gravedad:
            qs = qs.filter(gravedad=gravedad)
        return qs

    @staticmethod
    def get_activas_bloqueantes_participante(participante_id: int, evento_id: int = None) -> QuerySet[SancionIncidencia]:
        """Obtener sanciones activas de suspensión/expulsión para un participante"""
        hoy = timezone.localdate()
        qs = SancionIncidencia.objects.filter(
            participante_id=participante_id,
            estado='ACTIVA',
            tipo__in=['SUSPENSION', 'EXPULSION'],
        ).filter(Q(fecha_fin_suspension__isnull=True) | Q(fecha_fin_suspension__gte=hoy))
        if evento_id:
            qs = qs.filter(evento_id=evento_id)
        return qs

    @staticmethod
    def create(
        evento_id: int,
        tipo: str,
        gravedad: str,
        descripcion: str,
        encuentro_id: int = None,
        participante_id: int = None,
        equipo_id: int = None,
        fecha_incidencia=None,
        fecha_fin_suspension=None,
        estado: str = 'ACTIVA',
        resolucion: str = None,
    ) -> SancionIncidencia:
        """Crear una nueva sanción o incidencia"""
        return SancionIncidencia.objects.create(
            evento_id=evento_id,
            encuentro_id=encuentro_id,
            participante_id=participante_id,
            equipo_id=equipo_id,
            tipo=tipo,
            gravedad=gravedad,
            descripcion=descripcion,
            fecha_incidencia=fecha_incidencia or timezone.now(),
            fecha_fin_suspension=fecha_fin_suspension,
            estado=estado,
            resolucion=resolucion,
        )

    @staticmethod
    def update(sancion: SancionIncidencia, **kwargs) -> SancionIncidencia:
        """Actualizar una sanción existente"""
        for field, value in kwargs.items():
            if value is not None:
                setattr(sancion, field, value)
        sancion.save()
        return sancion

    @staticmethod
    def delete(sancion_id: int) -> bool:
        """Eliminar una sanción por su ID"""
        try:
            sancion = SancionIncidencia.objects.get(pk=sancion_id)
            sancion.delete()
            return True
        except SancionIncidencia.DoesNotExist:
            return False


class ReporteRepository:
    """Repositorio especializado para consultas agregadas de reportes y estadísticas"""

    @staticmethod
    def obtener_conteos_globales() -> dict:
        """Obtener totales globales de todas las entidades del sistema"""
        return {
            'total_deportes': Deporte.objects.count(),
            'total_sedes': Sede.objects.count(),
            'total_equipos': Equipo.objects.count(),
            'total_participantes': Participante.objects.count(),
            'total_eventos': Evento.objects.count(),
            'total_encuentros': Encuentro.objects.count(),
            'total_acreditaciones': AcreditacionCheckIn.objects.count(),
            'total_checkins': AcreditacionCheckIn.objects.filter(estado='CHECK_IN').count(),
            'total_sanciones_activas': SancionIncidencia.objects.filter(estado='ACTIVA').count(),
        }

    @staticmethod
    def obtener_encuentros_evento(evento_id: int = None) -> QuerySet[Encuentro]:
        """Obtener encuentros para cálculos estadísticos"""
        qs = Encuentro.objects.select_related('evento', 'sede', 'equipo_local', 'equipo_visitante')
        if evento_id:
            qs = qs.filter(evento_id=evento_id)
        return qs

    @staticmethod
    def obtener_resumen_acreditaciones(evento_id: int = None) -> list:
        """Agrupar acreditaciones por estado"""
        qs = AcreditacionCheckIn.objects.all()
        if evento_id:
            qs = qs.filter(evento_id=evento_id)
        return list(qs.values('estado').annotate(total=Count('id')).order_by('estado'))

    @staticmethod
    def obtener_resumen_sanciones(evento_id: int = None) -> dict:
        """Agrupar sanciones por tipo, gravedad y estado"""
        qs = SancionIncidencia.objects.all()
        if evento_id:
            qs = qs.filter(evento_id=evento_id)
        return {
            'por_tipo': list(qs.values('tipo').annotate(total=Count('id')).order_by('-total')),
            'por_gravedad': list(qs.values('gravedad').annotate(total=Count('id')).order_by('-total')),
            'por_estado': list(qs.values('estado').annotate(total=Count('id')).order_by('-total')),
            'total': qs.count(),
        }

    @staticmethod
    def obtener_uso_sedes(evento_id: int = None) -> list:
        """Obtener cantidad de encuentros por sede"""
        qs = Encuentro.objects.all()
        if evento_id:
            qs = qs.filter(evento_id=evento_id)
        return list(
            qs.values('sede__id', 'sede__nombre', 'sede__ciudad', 'sede__capacidad')
            .annotate(total_encuentros=Count('id'))
            .order_by('-total_encuentros')
        )
