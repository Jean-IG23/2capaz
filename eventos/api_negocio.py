import json
import logging
import socket
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import connection
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
from .layer_bridge import ejecutar_servicio_local
from .services import ReporteService

logger = logging.getLogger(__name__)


@require_GET
def health_negocio(request):
    """Endpoint de salud de Capa 1 (nodo-aplicacion) y conectividad con Capa 2 (nodo-datos)."""
    db_status = 'OK'
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception as exc:
        db_status = str(exc)

    return JsonResponse({
        'architecture': '2-capas',
        'node': getattr(settings, 'NODE_NAME', 'nodo-aplicacion'),
        'layer': getattr(settings, 'NODE_ROLE', 'APLICACION'),
        'hostname': socket.gethostname(),
        'data_node': getattr(settings, 'DATA_NODE_NAME', 'nodo-datos'),
        'db_host': settings.DATABASES['default'].get('HOST') or 'localhost',
        'db_status': db_status,
        'timestamp': timezone.now().isoformat(),
    })


@csrf_exempt
@require_POST
def dispatch_negocio(request):
    """Ejecutar reglas de negocio en Capa 1 y persistir vía Repositories en Capa 2."""
    origin = request.headers.get('X-Layer-Origin', getattr(settings, 'NODE_NAME', 'nodo-aplicacion'))
    try:
        body = json.loads(request.body.decode('utf-8'))
        service_name = body.get('service')
        method_name = body.get('method')
        payload = body.get('payload') or {}
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({'ok': False, 'error': 'Payload JSON inválido'}, status=400)

    logger.info(
        "[%s] Origen [%s] -> %s.%s -> [%s]",
        getattr(settings, 'NODE_NAME', 'nodo-aplicacion'),
        origin,
        service_name,
        method_name,
        getattr(settings, 'DATA_NODE_NAME', 'nodo-datos'),
    )

    try:
        resultado = ejecutar_servicio_local(service_name, method_name, payload)
        result_id = getattr(resultado, 'pk', None) if not isinstance(resultado, bool) else None
        return JsonResponse({
            'ok': True,
            'result_id': result_id,
            'result_bool': resultado if isinstance(resultado, bool) else None,
            'node': getattr(settings, 'NODE_NAME', 'nodo-aplicacion'),
            'data_node': getattr(settings, 'DATA_NODE_NAME', 'nodo-datos'),
        }, status=200)
    except ValidationError as exc:
        mensaje = '; '.join(exc.messages) if hasattr(exc, 'messages') else str(exc)
        return JsonResponse({
            'ok': False,
            'error': mensaje,
            'node': getattr(settings, 'NODE_NAME', 'nodo-aplicacion'),
        }, status=400)
    except Exception as exc:
        logger.exception("Error inesperado en nodo-aplicacion")
        return JsonResponse({'ok': False, 'error': str(exc)}, status=500)


@require_GET
def reporte_negocio(request):
    """Endpoint de reporte consolidado calculado en Capa 1 a partir de Capa 2."""
    evento_id = request.GET.get('evento_id')
    try:
        evento_int = int(evento_id) if evento_id else None
        reporte = ReporteService.generar_reporte_evento(evento_int)
        return JsonResponse({
            'ok': True,
            'node': getattr(settings, 'NODE_NAME', 'nodo-aplicacion'),
            'conteos_globales': reporte['conteos_globales'],
            'resumen_encuentros': reporte['resumen_encuentros'],
            'acreditaciones': reporte['acreditaciones'],
            'sanciones': reporte['sanciones'],
        })
    except (ValueError, ValidationError) as exc:
        return JsonResponse({'ok': False, 'error': str(exc)}, status=400)
