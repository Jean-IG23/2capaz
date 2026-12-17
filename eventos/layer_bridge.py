from collections import deque
from datetime import date, datetime
import json
import logging
import socket
import urllib.error
import urllib.request
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.utils.dateparse import parse_date, parse_datetime
from . import services

logger = logging.getLogger(__name__)

# Registro en memoria de trazas recientes entre capas para visualización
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
    """Convertir objetos date/datetime a ISO-8601 para transporte HTTP entre nodos."""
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
    """Reconstruir campos date/datetime recibidos desde el nodo de presentación."""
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
    """Ejecutar directamente un método de la capa de servicios."""
    service_cls = ALLOWED_SERVICES.get(service_name)
    if not service_cls:
        raise ValidationError(f"Servicio no permitido: {service_name}")

    method = getattr(service_cls, method_name, None)
    if not method:
        raise ValidationError(f"Operación no soportada: {service_name}.{method_name}")

    clean_payload = deserializar_payload(payload)
    return method(**clean_payload)


class LayerBridge:
    """Puente de comunicación entre la Capa de Presentación y la Capa de Lógica de Negocio."""

    @staticmethod
    def es_modo_distribuido() -> bool:
        return bool(getattr(settings, 'DISTRIBUTED_3_NODES', False))

    @staticmethod
    def _registrar_traza(servicio: str, metodo: str, estado: str, detalle: str, nodo_destino: str):
        RECENT_NODE_TRACES.appendleft({
            'timestamp': timezone.localtime().strftime('%H:%M:%S'),
            'origen': getattr(settings, 'NODE_NAME', 'nodo-presentacion'),
            'destino': nodo_destino,
            'datos': getattr(settings, 'DATA_NODE_NAME', 'nodo-datos'),
            'operacion': f"{servicio}.{metodo}",
            'estado': estado,
            'detalle': detalle,
        })

    @staticmethod
    def ejecutar(service_name: str, method_name: str, **payload):
        """
        Ejecuta la operación en nodo-negocio por HTTP cuando DISTRIBUTED_3_NODES=True,
        o en memoria en modo monolito/pruebas.
        """
        if not LayerBridge.es_modo_distribuido():
            logger.info("[MONOLITO] %s.%s", service_name, method_name)
            return ejecutar_servicio_local(service_name, method_name, payload)

        negocio_url = getattr(settings, 'NEGOCIO_URL', 'http://nodo-negocio:8001').rstrip('/')
        endpoint = f"{negocio_url}/api/negocio/dispatch/"
        body = json.dumps({
            'service': service_name,
            'method': method_name,
            'payload': serializar_payload(payload),
        }).encode('utf-8')

        req = urllib.request.Request(
            endpoint,
            data=body,
            headers={
                'Content-Type': 'application/json',
                'X-Layer-Origin': getattr(settings, 'NODE_NAME', 'nodo-presentacion'),
            },
            method='POST',
        )

        logger.info("[NODO-PRESENTACION] -> POST %s (%s.%s)", endpoint, service_name, method_name)
        try:
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                LayerBridge._registrar_traza(
                    service_name,
                    method_name,
                    'OK',
                    f"HTTP {resp.status} procesado por {data.get('node', 'nodo-negocio')}",
                    data.get('node', 'nodo-negocio'),
                )
                return data
        except urllib.error.HTTPError as err:
            raw = err.read().decode('utf-8', errors='replace')
            try:
                err_data = json.loads(raw)
                msg = err_data.get('error', raw)
            except json.JSONDecodeError:
                msg = raw or f"Error HTTP {err.code}"
            LayerBridge._registrar_traza(service_name, method_name, 'VALIDATION_ERROR', msg, 'nodo-negocio')
            raise ValidationError(msg)
        except urllib.error.URLError as err:
            msg = f"Capa de Lógica de Negocio (nodo-negocio) no disponible: {err.reason}"
            LayerBridge._registrar_traza(service_name, method_name, 'UNREACHABLE', msg, 'nodo-negocio')
            raise ValidationError(msg)

    @staticmethod
    def verificar_estado_nodos() -> dict:
        """Consultar el estado en vivo de los 3 nodos de la arquitectura."""
        presentacion_info = {
            'nombre': getattr(settings, 'NODE_NAME', 'nodo-presentacion'),
            'capa': 'Capa 1: Presentación (Views / Forms / Templates)',
            'miembro': 'Miembro 1 - Frontend & Controladores',
            'host': socket.gethostname(),
            'estado': 'ONLINE',
            'modo': 'Distribuido (3 Nodos)' if LayerBridge.es_modo_distribuido() else 'Local Integrado',
        }

        if not LayerBridge.es_modo_distribuido():
            negocio_info = {
                'nombre': 'servicios-locales',
                'capa': 'Capa 2: Lógica de Negocio (Services)',
                'miembro': 'Miembro 2 - Reglas de Negocio',
                'host': socket.gethostname(),
                'estado': 'ONLINE (In-Process)',
            }
            datos_info = {
                'nombre': 'sqlite3 / db-local',
                'capa': 'Capa 3: Acceso a Datos (Repositories / ORM / BD)',
                'miembro': 'Miembro 3 - Persistencia & BD',
                'host': 'localhost',
                'estado': 'ONLINE',
            }
            return {
                'presentacion': presentacion_info,
                'negocio': negocio_info,
                'datos': datos_info,
                'trazas': list(RECENT_NODE_TRACES),
            }

        negocio_url = getattr(settings, 'NEGOCIO_URL', 'http://nodo-negocio:8001').rstrip('/')
        try:
            with urllib.request.urlopen(f"{negocio_url}/api/negocio/health/", timeout=4) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                negocio_info = {
                    'nombre': data.get('node', 'nodo-negocio'),
                    'capa': 'Capa 2: Lógica de Negocio (Services)',
                    'miembro': 'Miembro 2 - Reglas de Negocio',
                    'host': data.get('hostname', 'nodo-negocio'),
                    'estado': 'ONLINE',
                }
                datos_info = {
                    'nombre': data.get('data_node', 'nodo-datos'),
                    'capa': 'Capa 3: Acceso a Datos (Repositories / PostgreSQL)',
                    'miembro': 'Miembro 3 - Persistencia & BD',
                    'host': data.get('db_host', 'nodo-datos'),
                    'estado': 'ONLINE' if data.get('db_status') == 'OK' else f"ERROR: {data.get('db_status')}",
                }
        except Exception as exc:
            negocio_info = {
                'nombre': 'nodo-negocio',
                'capa': 'Capa 2: Lógica de Negocio (Services)',
                'miembro': 'Miembro 2 - Reglas de Negocio',
                'host': negocio_url,
                'estado': f'OFFLINE ({exc})',
            }
            datos_info = {
                'nombre': getattr(settings, 'DATA_NODE_NAME', 'nodo-datos'),
                'capa': 'Capa 3: Acceso a Datos (Repositories / PostgreSQL)',
                'miembro': 'Miembro 3 - Persistencia & BD',
                'host': getattr(settings, 'DATA_NODE_NAME', 'nodo-datos'),
                'estado': 'INACCESIBLE DESDE NEGOCIO',
            }

        return {
            'presentacion': presentacion_info,
            'negocio': negocio_info,
            'datos': datos_info,
            'trazas': list(RECENT_NODE_TRACES),
        }
