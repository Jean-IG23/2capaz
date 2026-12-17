from collections import deque
from datetime import date, datetime
import logging
import socket
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import connection
from django.utils import timezone
from django.utils.dateparse import parse_date, parse_datetime
from . import services

logger = logging.getLogger(__name__)

# Registro en memoria de trazas recientes entre Capa 1 (Aplicación) y Capa 2 (Datos)
RECENT_NODE_TRACES = deque(maxlen=15)

ALLOWED_SERVICES = {
    'DeporteService': services.DeporteService,
    'SedeService': services.SedeService,
    'EquipoService': services.EquipoService,
    'ParticipanteService': services.ParticipanteService,
    'EventoService': services.EventoService,
    'EncuentroService': services.EncuentroService,
    'AcreditacionService': services.AcreditacionService,
    'SancionService': services.SancionService,
}

DATETIME_FIELDS = {'fecha', 'fecha_hora', 'fecha_incidencia'}
DATE_FIELDS = {'fecha_fundacion', 'fecha_fin_suspension'}


def serializar_payload(payload: dict) -> dict:
    """Convertir objetos date/datetime a ISO-8601."""
    serialized = {}
    for key, value in payload.items():
        if isinstance(value, datetime):
            serialized[key] = value.isoformat()
        elif isinstance(value, date):
            serialized[key] = value.isoformat()
        else:
            serialized[key] = value
    return serialized


def deserializar_payload(payload: dict) -> dict:
    """Reconstruir campos date/datetime si llegan en formato ISO."""
    parsed = {}
    for key, value in payload.items():
        if value is not None and isinstance(value, str):
            if key in DATETIME_FIELDS:
                dt = parse_datetime(value)
                if dt is not None:
                    if timezone.is_naive(dt):
                        dt = timezone.make_aware(dt, timezone.get_current_timezone())
                    parsed[key] = dt
                    continue
            elif key in DATE_FIELDS:
                d = parse_date(value)
                if d is not None:
                    parsed[key] = d
                    continue
        parsed[key] = value
    return parsed


def ejecutar_servicio_local(service_name: str, method_name: str, payload: dict):
    """Ejecutar directamente un método de la capa de servicios (Capa 1)."""
    service_cls = ALLOWED_SERVICES.get(service_name)
    if not service_cls:
        raise ValidationError(f"Servicio no permitido: {service_name}")

    method = getattr(service_cls, method_name, None)
    if not method:
        raise ValidationError(f"Operación no soportada: {service_name}.{method_name}")

    clean_payload = deserializar_payload(payload)
    return method(**clean_payload)


class LayerBridge:
    """Puente de comunicación entre Capa 1 (Aplicación: Presentación + Negocio) y Capa 2 (Datos)."""

    @staticmethod
    def _registrar_traza(servicio: str, metodo: str, estado: str, detalle: str):
        RECENT_NODE_TRACES.appendleft({
            'timestamp': timezone.localtime().strftime('%H:%M:%S'),
            'origen': getattr(settings, 'NODE_NAME', 'nodo-aplicacion'),
            'destino': getattr(settings, 'DATA_NODE_NAME', 'nodo-datos'),
            'operacion': f"{servicio}.{metodo}",
            'estado': estado,
            'detalle': detalle,
        })

    @staticmethod
    def ejecutar(service_name: str, method_name: str, **payload):
        """
        Ejecuta la lógica de negocio en Capa 1 (nodo-aplicacion) y persiste
        mediante Repositories/ORM en Capa 2 (nodo-datos).
        """
        nodo_app = getattr(settings, 'NODE_NAME', 'nodo-aplicacion')
        nodo_datos = getattr(settings, 'DATA_NODE_NAME', 'nodo-datos')
        logger.info("[%s] %s.%s -> [%s]", nodo_app, service_name, method_name, nodo_datos)

        try:
            resultado = ejecutar_servicio_local(service_name, method_name, payload)
            LayerBridge._registrar_traza(
                service_name,
                method_name,
                'OK',
                f"Validado en {nodo_app} (Capa 1) y persistido en {nodo_datos} (Capa 2)",
            )
            return resultado
        except ValidationError as exc:
            msg = '; '.join(exc.messages) if hasattr(exc, 'messages') else str(exc)
            LayerBridge._registrar_traza(service_name, method_name, 'VALIDATION_ERROR', msg)
            raise
        except Exception as exc:
            LayerBridge._registrar_traza(service_name, method_name, 'DB_ERROR', str(exc))
            raise ValidationError(f"Error al comunicar con Capa 2 ({nodo_datos}): {exc}")

    @staticmethod
    def verificar_estado_nodos() -> dict:
        """Consultar el estado en vivo de los 2 nodos (Capa 1 Aplicación y Capa 2 Datos)."""
        db_config = settings.DATABASES['default']
        db_engine = db_config.get('ENGINE', '')
        motor_bd = 'PostgreSQL 15' if 'postgresql' in db_engine else 'SQLite (Local)'
        db_host = db_config.get('HOST') or 'localhost'

        aplicacion_info = {
            'nombre': getattr(settings, 'NODE_NAME', 'nodo-aplicacion'),
            'capa': 'Capa 1: Aplicación (Presentación + Lógica de Negocio)',
            'miembro': 'Miembro 1 — Rama: capa-aplicacion',
            'componentes': 'views.py, forms.py, templates/, services.py',
            'host': socket.gethostname(),
            'modo': 'Arquitectura en 2 Capas (2 Nodos)',
            'estado': 'ONLINE',
        }

        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
            db_estado = 'ONLINE'
        except Exception as exc:
            db_estado = f'OFFLINE ({exc})'

        datos_info = {
            'nombre': getattr(settings, 'DATA_NODE_NAME', 'nodo-datos'),
            'capa': 'Capa 2: Acceso a Datos y Persistencia',
            'miembro': 'Miembro 2 — Rama: capa-datos',
            'componentes': f'models.py, repositories.py, {motor_bd}',
            'host': db_host,
            'motor': motor_bd,
            'estado': db_estado,
        }

        return {
            'aplicacion': aplicacion_info,
            'datos': datos_info,
            'trazas': list(RECENT_NODE_TRACES),
        }
