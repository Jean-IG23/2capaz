# ADR-003: Despliegue en Docker con Simulación Distribuida en 3 Nodos y PostgreSQL

- **Estado**: Aceptado
- **Fecha**: 2026-12-17
- **Decisores**: Equipo completo (Nodos 1, 2 y 3)

## Contexto
El archivo `docker-compose.yml` original definía únicamente 2 servicios (`web` y `db`), mientras `settings.py` seguía apuntando a SQLite y `requirements.txt` carecía de `psycopg2-binary`. Además, se requiere simular la operación de los 3 miembros del equipo ejecutando cada capa en su propio nodo.

## Decisión
1. Configurar `settings.py` mediante variables de entorno para usar **PostgreSQL 15** en Docker (`DB_ENGINE=postgresql`) y mantener **SQLite** como respaldo local para pruebas rápidas y CI.
2. Agregar `psycopg2-binary` en `requirements.txt`.
3. Desplegar **3 nodos independientes** en `docker-compose.yml` sobre una red bridge `ncapas_net`:
   - `nodo-presentacion` (puerto `8000`, `NODE_ROLE=PRESENTACION`)
   - `nodo-negocio` (puerto `8001`, `NODE_ROLE=NEGOCIO`, expone `/api/negocio/health/`, `/api/negocio/dispatch/`, `/api/negocio/reporte/`)
   - `nodo-datos` (puerto `5432`, PostgreSQL 15 con volumen persistente `postgres_data`)
4. Implementar `eventos/layer_bridge.py` para que en modo `DISTRIBUTED_3_NODES=1` todas las operaciones de negocio viajen por HTTP desde `nodo-presentacion` hacia `nodo-negocio`, que a su vez persiste en `nodo-datos`.

## Consecuencias
- **Positivas**: Demostración real y observable en logs de la comunicación entre los 3 nodos; tolerancia a fallos verificable si se detiene `nodo-negocio`; compatibilidad total con pruebas locales en modo monolito.
- **Negativas**: Latencia de serialización HTTP JSON entre presentación y negocio en operaciones de escritura.
