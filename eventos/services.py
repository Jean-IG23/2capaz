from typing import Optional
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import (
    AcreditacionCheckIn,
    Deporte,
    Encuentro,
    Equipo,
    Evento,
    Participante,
    SancionIncidencia,
    Sede,
)
from .repositories import (
    AcreditacionRepository,
    DeporteRepository,
    EncuentroRepository,
    EquipoRepository,
    EventoRepository,
    ParticipanteRepository,
    ReporteRepository,
    SancionRepository,
    SedeRepository,
)


def _limpiar_texto_requerido(valor: str, mensaje_error: str) -> str:
    """Validar y normalizar un campo de texto obligatorio."""
    if not valor or not valor.strip():
        raise ValidationError(mensaje_error)
    return valor.strip()


class DeporteService:
    """Servicio con lógica de negocio para Deporte"""

    @staticmethod
    def obtener_todos():
        """Obtener todos los deportes"""
        return DeporteRepository.get_all()

    @staticmethod
    def obtener_por_id(deporte_id: int) -> Optional[Deporte]:
        """Obtener un deporte por su ID"""
        return DeporteRepository.get_by_id(deporte_id)

    @staticmethod
    def crear(nombre: str, descripcion: str = None) -> Deporte:
        """Crear un nuevo deporte con validaciones de negocio"""
        nombre_limpio = _limpiar_texto_requerido(nombre, "El nombre del deporte es obligatorio")
        if DeporteRepository.get_by_nombre(nombre_limpio):
            raise ValidationError(f"Ya existe un deporte con el nombre '{nombre_limpio}'")
        return DeporteRepository.create(nombre=nombre_limpio, descripcion=descripcion)

    @staticmethod
    def actualizar(deporte_id: int, nombre: str = None, descripcion: str = None) -> Deporte:
        """Actualizar un deporte existente con validaciones"""
        deporte = DeporteRepository.get_by_id(deporte_id)
        if not deporte:
            raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")

        if nombre is not None:
            nombre = _limpiar_texto_requerido(nombre, "El nombre del deporte no puede estar vacío")
            deporte_existente = DeporteRepository.get_by_nombre(nombre)
            if deporte_existente and deporte_existente.id != deporte_id:
                raise ValidationError(f"Ya existe otro deporte con el nombre '{nombre}'")

        return DeporteRepository.update(deporte, nombre=nombre, descripcion=descripcion)

    @staticmethod
    def eliminar(deporte_id: int) -> bool:
        """Eliminar un deporte con validaciones de negocio"""
        deporte = DeporteRepository.get_by_id(deporte_id)
        if not deporte:
            raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")

        if EventoRepository.get_by_deporte(deporte_id).exists():
            raise ValidationError(
                f"No se puede eliminar el deporte '{deporte.nombre}' porque tiene eventos asociados"
            )
        if EquipoRepository.get_by_deporte(deporte_id).exists():
            raise ValidationError(
                f"No se puede eliminar el deporte '{deporte.nombre}' porque tiene equipos asociados"
            )

        return DeporteRepository.delete(deporte_id)


class SedeService:
    """Servicio con lógica de negocio para Sedes y Escenarios deportivos"""

    @staticmethod
    def obtener_todas():
        """Obtener todas las sedes"""
        return SedeRepository.get_all()

    @staticmethod
    def obtener_disponibles():
        """Obtener solo las sedes disponibles"""
        return SedeRepository.get_disponibles()

    @staticmethod
    def obtener_por_id(sede_id: int) -> Optional[Sede]:
        """Obtener una sede por su ID"""
        return SedeRepository.get_by_id(sede_id)

    @staticmethod
    def crear(
        nombre: str,
        tipo: str,
        direccion: str,
        ciudad: str,
        capacidad: int = 100,
        disponible: bool = True,
        observaciones: str = None,
    ) -> Sede:
        """Crear una nueva sede con validaciones de negocio"""
        nombre_limpio = _limpiar_texto_requerido(nombre, "El nombre de la sede es obligatorio")
        direccion_limpia = _limpiar_texto_requerido(direccion, "La dirección de la sede es obligatoria")
        ciudad_limpia = _limpiar_texto_requerido(ciudad, "La ciudad de la sede es obligatoria")

        if capacidad is None or capacidad <= 0:
            raise ValidationError("La capacidad de aforo debe ser mayor a 0")

        if SedeRepository.get_by_nombre(nombre_limpio):
            raise ValidationError(f"Ya existe una sede con el nombre '{nombre_limpio}'")

        return SedeRepository.create(
            nombre=nombre_limpio,
            tipo=tipo or 'POLIDEPORTIVO',
            direccion=direccion_limpia,
            ciudad=ciudad_limpia,
            capacidad=capacidad,
            disponible=disponible,
            observaciones=observaciones,
        )

    @staticmethod
    def actualizar(
        sede_id: int,
        nombre: str = None,
        tipo: str = None,
        direccion: str = None,
        ciudad: str = None,
        capacidad: int = None,
        disponible: bool = None,
        observaciones: str = None,
    ) -> Sede:
        """Actualizar una sede existente con validaciones"""
        sede = SedeRepository.get_by_id(sede_id)
        if not sede:
            raise ValidationError(f"No se encontró la sede con ID {sede_id}")

        if nombre is not None:
            nombre = _limpiar_texto_requerido(nombre, "El nombre de la sede no puede estar vacío")
            existente = SedeRepository.get_by_nombre(nombre)
            if existente and existente.id != sede_id:
                raise ValidationError(f"Ya existe otra sede con el nombre '{nombre}'")

        if direccion is not None:
            direccion = _limpiar_texto_requerido(direccion, "La dirección no puede estar vacía")
        if ciudad is not None:
            ciudad = _limpiar_texto_requerido(ciudad, "La ciudad no puede estar vacía")
        if capacidad is not None and capacidad <= 0:
            raise ValidationError("La capacidad de aforo debe ser mayor a 0")

        return SedeRepository.update(
            sede,
            nombre=nombre,
            tipo=tipo,
            direccion=direccion,
            ciudad=ciudad,
            capacidad=capacidad,
            disponible=disponible,
            observaciones=observaciones,
        )

    @staticmethod
    def eliminar(sede_id: int) -> bool:
        """Eliminar una sede si no tiene encuentros programados"""
        sede = SedeRepository.get_by_id(sede_id)
        if not sede:
            raise ValidationError(f"No se encontró la sede con ID {sede_id}")

        if EncuentroRepository.get_by_sede(sede_id).exists():
            raise ValidationError(
                f"No se puede eliminar la sede '{sede.nombre}' porque tiene encuentros asociados"
            )

        return SedeRepository.delete(sede_id)


class EquipoService:
    """Servicio con lógica de negocio para Equipo / Club deportivo"""

    @staticmethod
    def obtener_todos():
        """Obtener todos los equipos"""
        return EquipoRepository.get_all()

    @staticmethod
    def obtener_activos():
        """Obtener equipos activos"""
        return EquipoRepository.get_activos()

    @staticmethod
    def obtener_por_id(equipo_id: int) -> Optional[Equipo]:
        """Obtener un equipo por su ID"""
        return EquipoRepository.get_by_id(equipo_id)

    @staticmethod
    def obtener_por_deporte(deporte_id: int):
        """Obtener equipos filtrados por deporte"""
        return EquipoRepository.get_by_deporte(deporte_id)

    @staticmethod
    def crear(
        nombre: str,
        deporte_id: int,
        ciudad: str,
        fecha_fundacion=None,
        sigla: str = None,
        entrenador: str = None,
        estado: str = 'ACTIVO',
    ) -> Equipo:
        """Crear un nuevo equipo con validaciones de negocio"""
        nombre_limpio = _limpiar_texto_requerido(nombre, "El nombre del equipo es obligatorio")
        ciudad_limpia = _limpiar_texto_requerido(ciudad, "La ciudad del equipo es obligatoria")

        if not DeporteRepository.get_by_id(deporte_id):
            raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")

        if EquipoRepository.get_by_nombre(nombre_limpio):
            raise ValidationError(f"Ya existe un equipo con el nombre '{nombre_limpio}'")

        if fecha_fundacion and fecha_fundacion > timezone.localdate():
            raise ValidationError("La fecha de fundación no puede estar en el futuro")

        return EquipoRepository.create(
            nombre=nombre_limpio,
            deporte_id=deporte_id,
            ciudad=ciudad_limpia,
            fecha_fundacion=fecha_fundacion,
            sigla=sigla.strip().upper() if sigla else None,
            entrenador=entrenador.strip() if entrenador else None,
            estado=estado or 'ACTIVO',
        )

    @staticmethod
    def actualizar(
        equipo_id: int,
        nombre: str = None,
        deporte_id: int = None,
        ciudad: str = None,
        fecha_fundacion=None,
        sigla: str = None,
        entrenador: str = None,
        estado: str = None,
    ) -> Equipo:
        """Actualizar un equipo existente con validaciones"""
        equipo = EquipoRepository.get_by_id(equipo_id)
        if not equipo:
            raise ValidationError(f"No se encontró el equipo con ID {equipo_id}")

        if nombre is not None:
            nombre = _limpiar_texto_requerido(nombre, "El nombre del equipo no puede estar vacío")
            existente = EquipoRepository.get_by_nombre(nombre)
            if existente and existente.id != equipo_id:
                raise ValidationError(f"Ya existe otro equipo con el nombre '{nombre}'")

        if ciudad is not None:
            ciudad = _limpiar_texto_requerido(ciudad, "La ciudad del equipo no puede estar vacía")

        if deporte_id and not DeporteRepository.get_by_id(deporte_id):
            raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")

        if fecha_fundacion and fecha_fundacion > timezone.localdate():
            raise ValidationError("La fecha de fundación no puede estar en el futuro")

        return EquipoRepository.update(
            equipo,
            nombre=nombre,
            deporte_id=deporte_id,
            ciudad=ciudad,
            fecha_fundacion=fecha_fundacion,
            sigla=sigla.strip().upper() if sigla is not None else None,
            entrenador=entrenador.strip() if entrenador is not None else None,
            estado=estado,
        )

    @staticmethod
    def eliminar(equipo_id: int) -> bool:
        """Eliminar un equipo con validaciones de negocio"""
        equipo = EquipoRepository.get_by_id(equipo_id)
        if not equipo:
            raise ValidationError(f"No se encontró el equipo con ID {equipo_id}")

        if EncuentroRepository.get_by_equipo(equipo_id).exists():
            raise ValidationError(
                f"No se puede eliminar el equipo '{equipo.nombre}' porque tiene encuentros programados"
            )

        return EquipoRepository.delete(equipo_id)


class ParticipanteService:
    """Servicio con lógica de negocio para Participante"""

    @staticmethod
    def obtener_todos():
        """Obtener todos los participantes"""
        return ParticipanteRepository.get_all()

    @staticmethod
    def obtener_por_id(participante_id: int) -> Optional[Participante]:
        """Obtener un participante por su ID"""
        return ParticipanteRepository.get_by_id(participante_id)

    @staticmethod
    def crear(
        nombre: str,
        apellido: str,
        email: str,
        telefono: str = None,
        equipo_id: int = None,
    ) -> Participante:
        """Crear un nuevo participante con validaciones de negocio"""
        nombre_limpio = _limpiar_texto_requerido(nombre, "El nombre es obligatorio")
        apellido_limpio = _limpiar_texto_requerido(apellido, "El apellido es obligatorio")
        email_limpio = _limpiar_texto_requerido(email, "El email es obligatorio").lower()

        if '@' not in email_limpio:
            raise ValidationError("El email no tiene un formato válido")

        if ParticipanteRepository.get_by_email(email_limpio):
            raise ValidationError(f"Ya existe un participante con el email '{email_limpio}'")

        if equipo_id and not EquipoRepository.get_by_id(equipo_id):
            raise ValidationError(f"No se encontró el equipo con ID {equipo_id}")

        return ParticipanteRepository.create(
            nombre=nombre_limpio,
            apellido=apellido_limpio,
            email=email_limpio,
            telefono=telefono.strip() if telefono else None,
            equipo_id=equipo_id,
        )

    @staticmethod
    def actualizar(
        participante_id: int,
        nombre: str = None,
        apellido: str = None,
        email: str = None,
        telefono: str = None,
        equipo_id: int = None,
        actualizar_equipo: bool = False,
    ) -> Participante:
        """Actualizar un participante existente con validaciones"""
        participante = ParticipanteRepository.get_by_id(participante_id)
        if not participante:
            raise ValidationError(f"No se encontró el participante con ID {participante_id}")

        if nombre is not None:
            nombre = _limpiar_texto_requerido(nombre, "El nombre no puede estar vacío")
        if apellido is not None:
            apellido = _limpiar_texto_requerido(apellido, "El apellido no puede estar vacío")
        if email is not None:
            email = _limpiar_texto_requerido(email, "El email no puede estar vacío").lower()
            if '@' not in email:
                raise ValidationError("El email no tiene un formato válido")
            existente = ParticipanteRepository.get_by_email(email)
            if existente and existente.id != participante_id:
                raise ValidationError(f"Ya existe otro participante con el email '{email}'")

        if equipo_id and not EquipoRepository.get_by_id(equipo_id):
            raise ValidationError(f"No se encontró el equipo con ID {equipo_id}")

        return ParticipanteRepository.update(
            participante,
            nombre=nombre,
            apellido=apellido,
            email=email,
            telefono=telefono.strip() if telefono else None,
            equipo_id=equipo_id,
            actualizar_equipo=actualizar_equipo,
        )

    @staticmethod
    def eliminar(participante_id: int) -> bool:
        """Eliminar un participante con validaciones de negocio"""
        if not ParticipanteRepository.get_by_id(participante_id):
            raise ValidationError(f"No se encontró el participante con ID {participante_id}")
        return ParticipanteRepository.delete(participante_id)


class EventoService:
    """Servicio con lógica de negocio para Evento"""

    @staticmethod
    def obtener_todos():
        """Obtener todos los eventos"""
        return EventoRepository.get_all()

    @staticmethod
    def obtener_por_id(evento_id: int) -> Optional[Evento]:
        """Obtener un evento por su ID"""
        return EventoRepository.get_by_id(evento_id)

    @staticmethod
    def obtener_futuros():
        """Obtener eventos futuros"""
        return EventoRepository.get_futuros()

    @staticmethod
    def obtener_pasados():
        """Obtener eventos pasados"""
        return EventoRepository.get_pasados()

    @staticmethod
    def obtener_por_deporte(deporte_id: int):
        """Obtener eventos filtrados por deporte"""
        return EventoRepository.get_by_deporte(deporte_id)

    @staticmethod
    def crear(
        nombre: str,
        deporte_id: int,
        fecha,
        lugar: str,
        descripcion: str = None,
        sede_id: int = None,
    ) -> Evento:
        """Crear un nuevo evento con validaciones de negocio"""
        nombre_limpio = _limpiar_texto_requerido(nombre, "El nombre del evento es obligatorio")
        lugar_limpio = _limpiar_texto_requerido(lugar, "El lugar del evento es obligatorio")

        if not DeporteRepository.get_by_id(deporte_id):
            raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")

        if sede_id and not SedeRepository.get_by_id(sede_id):
            raise ValidationError(f"No se encontró la sede con ID {sede_id}")

        if fecha and fecha < timezone.now():
            raise ValidationError("No se pueden crear eventos en el pasado")

        return EventoRepository.create(
            nombre=nombre_limpio,
            deporte_id=deporte_id,
            fecha=fecha,
            lugar=lugar_limpio,
            descripcion=descripcion,
            sede_id=sede_id,
        )

    @staticmethod
    def actualizar(
        evento_id: int,
        nombre: str = None,
        deporte_id: int = None,
        fecha=None,
        lugar: str = None,
        descripcion: str = None,
        sede_id: int = None,
        actualizar_sede: bool = False,
    ) -> Evento:
        """Actualizar un evento existente con validaciones"""
        evento = EventoRepository.get_by_id(evento_id)
        if not evento:
            raise ValidationError(f"No se encontró el evento con ID {evento_id}")

        if nombre is not None:
            nombre = _limpiar_texto_requerido(nombre, "El nombre del evento no puede estar vacío")
        if lugar is not None:
            lugar = _limpiar_texto_requerido(lugar, "El lugar del evento no puede estar vacío")
        if deporte_id and not DeporteRepository.get_by_id(deporte_id):
            raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")
        if sede_id and not SedeRepository.get_by_id(sede_id):
            raise ValidationError(f"No se encontró la sede con ID {sede_id}")
        if fecha and fecha < timezone.now():
            raise ValidationError("No se puede cambiar la fecha del evento al pasado")

        return EventoRepository.update(
            evento,
            nombre=nombre,
            deporte_id=deporte_id,
            fecha=fecha,
            lugar=lugar,
            descripcion=descripcion,
            sede_id=sede_id,
            actualizar_sede=actualizar_sede,
        )

    @staticmethod
    def eliminar(evento_id: int) -> bool:
        """Eliminar un evento con validaciones de negocio"""
        if not EventoRepository.get_by_id(evento_id):
            raise ValidationError(f"No se encontró el evento con ID {evento_id}")
        return EventoRepository.delete(evento_id)

    @staticmethod
    def inscribir_participante(evento_id: int, participante_id: int, numero_inscripcion: str = None) -> bool:
        """Inscribir un participante a un evento con validaciones"""
        evento = EventoRepository.get_by_id(evento_id)
        if not evento:
            raise ValidationError(f"No se encontró el evento con ID {evento_id}")

        participante = ParticipanteRepository.get_by_id(participante_id)
        if not participante:
            raise ValidationError(f"No se encontró el participante con ID {participante_id}")

        if evento.participantes.filter(pk=participante_id).exists():
            raise ValidationError(
                f"El participante '{participante.nombre_completo}' ya está inscrito en este evento"
            )

        if evento.fecha < timezone.now():
            raise ValidationError("No se pueden inscribir participantes a eventos pasados")

        EventoRepository.agregar_participante(evento_id, participante_id, numero_inscripcion)
        return True

    @staticmethod
    def desinscribir_participante(evento_id: int, participante_id: int) -> bool:
        """Desinscribir un participante de un evento"""
        if not EventoRepository.get_by_id(evento_id):
            raise ValidationError(f"No se encontró el evento con ID {evento_id}")
        if not ParticipanteRepository.get_by_id(participante_id):
            raise ValidationError(f"No se encontró el participante con ID {participante_id}")
        return EventoRepository.remover_participante(evento_id, participante_id)


class EncuentroService:
    """Servicio con lógica de negocio para Calendario y Programación de Encuentros"""

    @staticmethod
    def obtener_todos():
        """Obtener todos los encuentros"""
        return EncuentroRepository.get_all()

    @staticmethod
    def obtener_filtrados(evento_id: int = None, sede_id: int = None, estado: str = None):
        """Obtener encuentros filtrados"""
        return EncuentroRepository.get_filtrados(evento_id=evento_id, sede_id=sede_id, estado=estado)

    @staticmethod
    def obtener_por_id(encuentro_id: int) -> Optional[Encuentro]:
        """Obtener un encuentro por su ID"""
        return EncuentroRepository.get_by_id(encuentro_id)

    @staticmethod
    def _validar_participantes_y_sede(
        evento_id: int,
        sede_id: int,
        equipo_local_id: int,
        equipo_visitante_id: int,
        fecha_hora,
        duracion_minutos: int,
        excluir_id: int = None,
    ):
        """Validar reglas compartidas de creación y actualización de encuentros."""
        evento = EventoRepository.get_by_id(evento_id)
        if not evento:
            raise ValidationError(f"No se encontró el evento con ID {evento_id}")

        sede = SedeRepository.get_by_id(sede_id)
        if not sede:
            raise ValidationError(f"No se encontró la sede con ID {sede_id}")
        if not sede.disponible:
            raise ValidationError(f"La sede '{sede.nombre}' no se encuentra disponible para programación")

        if equipo_local_id == equipo_visitante_id:
            raise ValidationError("El equipo local y el equipo visitante no pueden ser el mismo")

        local = EquipoRepository.get_by_id(equipo_local_id)
        visitante = EquipoRepository.get_by_id(equipo_visitante_id)
        if not local or not visitante:
            raise ValidationError("Debe seleccionar equipos locales y visitantes válidos")

        if local.deporte_id != evento.deporte_id or visitante.deporte_id != evento.deporte_id:
            raise ValidationError(
                f"Ambos equipos deben pertenecer al deporte del evento ({evento.deporte.nombre})"
            )

        if local.estado != 'ACTIVO':
            raise ValidationError(f"El equipo local '{local.nombre}' no está en estado ACTIVO")
        if visitante.estado != 'ACTIVO':
            raise ValidationError(f"El equipo visitante '{visitante.nombre}' no está en estado ACTIVO")

        if duracion_minutos <= 0:
            raise ValidationError("La duración del encuentro debe ser mayor a 0 minutos")

        if EncuentroRepository.get_conflictos_sede(
            sede_id=sede_id,
            fecha_hora=fecha_hora,
            duracion_minutos=duracion_minutos,
            excluir_id=excluir_id,
        ).exists():
            raise ValidationError(
                f"Conflicto de calendario: la sede '{sede.nombre}' ya tiene un encuentro programado en ese horario"
            )

    @staticmethod
    def programar(
        evento_id: int,
        sede_id: int,
        equipo_local_id: int,
        equipo_visitante_id: int,
        fecha_hora,
        duracion_minutos: int = 90,
        jornada: str = None,
        observaciones: str = None,
    ) -> Encuentro:
        """Programar un nuevo encuentro en el calendario"""
        if fecha_hora and fecha_hora < timezone.now():
            raise ValidationError("No se pueden programar encuentros en el pasado")

        EncuentroService._validar_participantes_y_sede(
            evento_id=evento_id,
            sede_id=sede_id,
            equipo_local_id=equipo_local_id,
            equipo_visitante_id=equipo_visitante_id,
            fecha_hora=fecha_hora,
            duracion_minutos=duracion_minutos,
        )

        return EncuentroRepository.create(
            evento_id=evento_id,
            sede_id=sede_id,
            equipo_local_id=equipo_local_id,
            equipo_visitante_id=equipo_visitante_id,
            fecha_hora=fecha_hora,
            duracion_minutos=duracion_minutos,
            jornada=jornada.strip() if jornada else None,
            observaciones=observaciones,
        )

    @staticmethod
    def actualizar(
        encuentro_id: int,
        evento_id: int = None,
        sede_id: int = None,
        equipo_local_id: int = None,
        equipo_visitante_id: int = None,
        fecha_hora=None,
        duracion_minutos: int = None,
        jornada: str = None,
        estado: str = None,
        marcador_local: int = None,
        marcador_visitante: int = None,
        observaciones: str = None,
    ) -> Encuentro:
        """Actualizar un encuentro programado o registrar su marcador"""
        encuentro = EncuentroRepository.get_by_id(encuentro_id)
        if not encuentro:
            raise ValidationError(f"No se encontró el encuentro con ID {encuentro_id}")

        evento_final = evento_id or encuentro.evento_id
        sede_final = sede_id or encuentro.sede_id
        local_final = equipo_local_id or encuentro.equipo_local_id
        visitante_final = equipo_visitante_id or encuentro.equipo_visitante_id
        fecha_final = fecha_hora or encuentro.fecha_hora
        duracion_final = duracion_minutos if duracion_minutos is not None else encuentro.duracion_minutos
        estado_final = estado or encuentro.estado

        if estado_final != 'CANCELADO':
            EncuentroService._validar_participantes_y_sede(
                evento_id=evento_final,
                sede_id=sede_final,
                equipo_local_id=local_final,
                equipo_visitante_id=visitante_final,
                fecha_hora=fecha_final,
                duracion_minutos=duracion_final,
                excluir_id=encuentro_id,
            )

        if marcador_local is not None and marcador_local < 0:
            raise ValidationError("El marcador local no puede ser negativo")
        if marcador_visitante is not None and marcador_visitante < 0:
            raise ValidationError("El marcador visitante no puede ser negativo")

        return EncuentroRepository.update(
            encuentro,
            evento_id=evento_final,
            sede_id=sede_final,
            equipo_local_id=local_final,
            equipo_visitante_id=visitante_final,
            fecha_hora=fecha_final,
            duracion_minutos=duracion_final,
            jornada=jornada.strip() if jornada is not None else None,
            estado=estado_final,
            marcador_local=marcador_local,
            marcador_visitante=marcador_visitante,
            observaciones=observaciones,
        )

    @staticmethod
    def eliminar(encuentro_id: int) -> bool:
        """Eliminar un encuentro programado"""
        if not EncuentroRepository.get_by_id(encuentro_id):
            raise ValidationError(f"No se encontró el encuentro con ID {encuentro_id}")
        return EncuentroRepository.delete(encuentro_id)


class AcreditacionService:
    """Servicio con lógica de negocio para Control de Asistencia y Acreditación (Check-in)"""

    @staticmethod
    def obtener_todas(evento_id: int = None, estado: str = None):
        """Obtener acreditaciones filtradas"""
        return AcreditacionRepository.get_filtradas(evento_id=evento_id, estado=estado)

    @staticmethod
    def obtener_por_id(acreditacion_id: int) -> Optional[AcreditacionCheckIn]:
        """Obtener una acreditación por su ID"""
        return AcreditacionRepository.get_by_id(acreditacion_id)

    @staticmethod
    def _generar_codigo(evento_id: int, participante_id: int) -> str:
        """Generar un código de acreditación único"""
        base = f"ACR-E{evento_id}-P{participante_id}"
        codigo = base
        sufijo = 1
        while AcreditacionRepository.get_by_codigo(codigo):
            codigo = f"{base}-{sufijo}"
            sufijo += 1
        return codigo

    @staticmethod
    def acreditar(
        evento_id: int,
        participante_id: int,
        rol: str = 'DEPORTISTA',
        equipo_id: int = None,
        encuentro_id: int = None,
        codigo_acreditacion: str = None,
        observaciones: str = None,
    ) -> AcreditacionCheckIn:
        """Emitir una acreditación para un participante"""
        evento = EventoRepository.get_by_id(evento_id)
        if not evento:
            raise ValidationError(f"No se encontró el evento con ID {evento_id}")

        participante = ParticipanteRepository.get_by_id(participante_id)
        if not participante:
            raise ValidationError(f"No se encontró el participante con ID {participante_id}")

        if encuentro_id:
            encuentro = EncuentroRepository.get_by_id(encuentro_id)
            if not encuentro or encuentro.evento_id != evento_id:
                raise ValidationError("El encuentro seleccionado no pertenece al evento indicado")

        if AcreditacionRepository.existe_duplicado(
            evento_id=evento_id,
            participante_id=participante_id,
            encuentro_id=encuentro_id,
        ):
            raise ValidationError(
                f"El participante '{participante.nombre_completo}' ya tiene acreditación registrada para este alcance"
            )

        sanciones_bloqueantes = SancionRepository.get_activas_bloqueantes_participante(
            participante_id=participante_id,
            evento_id=evento_id,
        )
        if sanciones_bloqueantes.exists():
            raise ValidationError(
                f"No se puede acreditar a '{participante.nombre_completo}': mantiene una suspensión o expulsión activa"
            )

        codigo = (codigo_acreditacion.strip().upper() if codigo_acreditacion
                  else AcreditacionService._generar_codigo(evento_id, participante_id))
        if AcreditacionRepository.get_by_codigo(codigo):
            raise ValidationError(f"El código de acreditación '{codigo}' ya existe")

        equipo_final = equipo_id or participante.equipo_id

        return AcreditacionRepository.create(
            evento_id=evento_id,
            participante_id=participante_id,
            equipo_id=equipo_final,
            encuentro_id=encuentro_id,
            codigo_acreditacion=codigo,
            rol=rol or 'DEPORTISTA',
            estado='ACREDITADO',
            observaciones=observaciones,
        )

    @staticmethod
    def realizar_checkin(acreditacion_id: int, observaciones: str = None) -> AcreditacionCheckIn:
        """Ejecutar el check-in presencial validando sanciones vigentes"""
        acreditacion = AcreditacionRepository.get_by_id(acreditacion_id)
        if not acreditacion:
            raise ValidationError(f"No se encontró la acreditación con ID {acreditacion_id}")

        if acreditacion.estado == 'CHECK_IN':
            raise ValidationError("Esta acreditación ya realizó Check-in anteriormente")
        if acreditacion.estado == 'RECHAZADO':
            raise ValidationError("No se puede hacer Check-in de una acreditación rechazada")

        sanciones = SancionRepository.get_activas_bloqueantes_participante(
            participante_id=acreditacion.participante_id,
            evento_id=acreditacion.evento_id,
        )
        if sanciones.exists():
            raise ValidationError(
                f"Check-in bloqueado: '{acreditacion.participante.nombre_completo}' tiene sanción activa"
            )

        return AcreditacionRepository.registrar_checkin(acreditacion, observaciones=observaciones)

    @staticmethod
    def marcar_ausente(acreditacion_id: int) -> AcreditacionCheckIn:
        """Marcar inasistencia de un participante acreditado"""
        acreditacion = AcreditacionRepository.get_by_id(acreditacion_id)
        if not acreditacion:
            raise ValidationError(f"No se encontró la acreditación con ID {acreditacion_id}")
        return AcreditacionRepository.update(acreditacion, estado='AUSENTE')

    @staticmethod
    def eliminar(acreditacion_id: int) -> bool:
        """Eliminar una acreditación"""
        if not AcreditacionRepository.get_by_id(acreditacion_id):
            raise ValidationError(f"No se encontró la acreditación con ID {acreditacion_id}")
        return AcreditacionRepository.delete(acreditacion_id)


class SancionService:
    """Servicio con lógica de negocio para Gestión de Sanciones e Incidencias"""

    @staticmethod
    def obtener_todas(evento_id: int = None, estado: str = None, gravedad: str = None):
        """Obtener sanciones filtradas"""
        return SancionRepository.get_filtradas(evento_id=evento_id, estado=estado, gravedad=gravedad)

    @staticmethod
    def obtener_por_id(sancion_id: int) -> Optional[SancionIncidencia]:
        """Obtener una sanción por su ID"""
        return SancionRepository.get_by_id(sancion_id)

    @staticmethod
    def registrar(
        evento_id: int,
        tipo: str,
        gravedad: str,
        descripcion: str,
        encuentro_id: int = None,
        participante_id: int = None,
        equipo_id: int = None,
        fecha_fin_suspension=None,
        resolucion: str = None,
    ) -> SancionIncidencia:
        """Registrar una nueva sanción o incidencia disciplinaria"""
        if not EventoRepository.get_by_id(evento_id):
            raise ValidationError(f"No se encontró el evento con ID {evento_id}")

        if not participante_id and not equipo_id:
            raise ValidationError("Debe asociar la sanción o incidencia a un participante o a un equipo")

        if participante_id and not ParticipanteRepository.get_by_id(participante_id):
            raise ValidationError(f"No se encontró el participante con ID {participante_id}")

        equipo = None
        if equipo_id:
            equipo = EquipoRepository.get_by_id(equipo_id)
            if not equipo:
                raise ValidationError(f"No se encontró el equipo con ID {equipo_id}")

        if encuentro_id:
            encuentro = EncuentroRepository.get_by_id(encuentro_id)
            if not encuentro or encuentro.evento_id != evento_id:
                raise ValidationError("El encuentro seleccionado no pertenece al evento indicado")

        descripcion_limpia = _limpiar_texto_requerido(
            descripcion, "La descripción de la sanción o incidencia es obligatoria"
        )

        if fecha_fin_suspension and fecha_fin_suspension < timezone.localdate():
            raise ValidationError("La fecha de fin de suspensión no puede ser anterior a hoy")

        sancion = SancionRepository.create(
            evento_id=evento_id,
            encuentro_id=encuentro_id,
            participante_id=participante_id,
            equipo_id=equipo_id,
            tipo=tipo,
            gravedad=gravedad,
            descripcion=descripcion_limpia,
            fecha_fin_suspension=fecha_fin_suspension,
            resolucion=resolucion,
        )

        if equipo and tipo in ['SUSPENSION', 'EXPULSION'] and not participante_id:
            EquipoRepository.update(equipo, estado='SUSPENDIDO')

        return sancion

    @staticmethod
    def cambiar_estado(sancion_id: int, estado: str, resolucion: str = None) -> SancionIncidencia:
        """Actualizar el estado y resolución de una sanción (Cumplida, Apelada, Anulada)"""
        sancion = SancionRepository.get_by_id(sancion_id)
        if not sancion:
            raise ValidationError(f"No se encontró la sanción con ID {sancion_id}")

        estados_validos = {'ACTIVA', 'CUMPLIDA', 'APELADA', 'ANULADA'}
        if estado not in estados_validos:
            raise ValidationError("Estado de sanción no válido")

        actualizada = SancionRepository.update(
            sancion,
            estado=estado,
            resolucion=resolucion if resolucion is not None else sancion.resolucion,
        )

        if sancion.equipo and estado in ['CUMPLIDA', 'ANULADA'] and sancion.equipo.estado == 'SUSPENDIDO':
            EquipoRepository.update(sancion.equipo, estado='ACTIVO')

        return actualizada

    @staticmethod
    def eliminar(sancion_id: int) -> bool:
        """Eliminar una sanción"""
        if not SancionRepository.get_by_id(sancion_id):
            raise ValidationError(f"No se encontró la sanción con ID {sancion_id}")
        return SancionRepository.delete(sancion_id)


class ReporteService:
    """Servicio para generación de reportes y estadísticas de eventos"""

    @staticmethod
    def obtener_dashboard_global() -> dict:
        """Obtener indicadores generales del sistema"""
        return ReporteRepository.obtener_conteos_globales()

    @staticmethod
    def _calcular_tabla_posiciones(encuentros) -> list:
        """Calcular tabla de posiciones y rendimiento de equipos a partir de encuentros finalizados"""
        tabla = {}

        def _init_equipo(equipo):
            if equipo.id not in tabla:
                tabla[equipo.id] = {
                    'equipo': equipo,
                    'pj': 0,
                    'pg': 0,
                    'pe': 0,
                    'pp': 0,
                    'gf': 0,
                    'gc': 0,
                    'dg': 0,
                    'pts': 0,
                }

        for enc in encuentros:
            if enc.estado != 'FINALIZADO':
                continue
            _init_equipo(enc.equipo_local)
            _init_equipo(enc.equipo_visitante)

            loc = tabla[enc.equipo_local.id]
            vis = tabla[enc.equipo_visitante.id]

            loc['pj'] += 1
            vis['pj'] += 1
            loc['gf'] += enc.marcador_local
            loc['gc'] += enc.marcador_visitante
            vis['gf'] += enc.marcador_visitante
            vis['gc'] += enc.marcador_local

            if enc.marcador_local > enc.marcador_visitante:
                loc['pg'] += 1
                loc['pts'] += 3
                vis['pp'] += 1
            elif enc.marcador_local < enc.marcador_visitante:
                vis['pg'] += 1
                vis['pts'] += 3
                loc['pp'] += 1
            else:
                loc['pe'] += 1
                vis['pe'] += 1
                loc['pts'] += 1
                vis['pts'] += 1

        for fila in tabla.values():
            fila['dg'] = fila['gf'] - fila['gc']

        return sorted(tabla.values(), key=lambda x: (-x['pts'], -x['dg'], -x['gf'], x['equipo'].nombre))

    @staticmethod
    def generar_reporte_evento(evento_id: int = None) -> dict:
        """Generar reporte consolidado general o filtrado para un evento específico"""
        evento = EventoRepository.get_by_id(evento_id) if evento_id else None
        if evento_id and not evento:
            raise ValidationError(f"No se encontró el evento con ID {evento_id}")

        encuentros = list(ReporteRepository.obtener_encuentros_evento(evento_id))
        tabla_posiciones = ReporteService._calcular_tabla_posiciones(encuentros)

        resumen_encuentros = {
            'total': len(encuentros),
            'programados': sum(1 for e in encuentros if e.estado == 'PROGRAMADO'),
            'en_curso': sum(1 for e in encuentros if e.estado == 'EN_CURSO'),
            'finalizados': sum(1 for e in encuentros if e.estado == 'FINALIZADO'),
            'cancelados': sum(1 for e in encuentros if e.estado in ['CANCELADO', 'APLAZADO']),
        }

        acreditaciones_raw = ReporteRepository.obtener_resumen_acreditaciones(evento_id)
        acreditaciones_map = {item['estado']: item['total'] for item in acreditaciones_raw}
        total_acred = sum(acreditaciones_map.values())
        total_checkin = acreditaciones_map.get('CHECK_IN', 0)
        tasa_asistencia = round((total_checkin / total_acred) * 100, 1) if total_acred > 0 else 0.0

        resumen_sanciones = ReporteRepository.obtener_resumen_sanciones(evento_id)
        uso_sedes = ReporteRepository.obtener_uso_sedes(evento_id)

        return {
            'evento': evento,
            'conteos_globales': ReporteRepository.obtener_conteos_globales(),
            'resumen_encuentros': resumen_encuentros,
            'tabla_posiciones': tabla_posiciones,
            'acreditaciones': {
                'total': total_acred,
                'checkin': total_checkin,
                'acreditados': acreditaciones_map.get('ACREDITADO', 0),
                'pendientes': acreditaciones_map.get('PENDIENTE', 0),
                'ausentes': acreditaciones_map.get('AUSENTE', 0),
                'tasa_asistencia': tasa_asistencia,
            },
            'sanciones': resumen_sanciones,
            'uso_sedes': uso_sedes,
        }
