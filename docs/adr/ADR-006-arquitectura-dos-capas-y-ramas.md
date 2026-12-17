# ADR-006: Despliegue Docker en 2 Capas (2 Nodos) y División por Ramas

- **Estado**: Aceptado
- **Fecha**: 2026-12-17
- **Decisores**: Miembro 1 (Rama `capa-aplicacion`) y Miembro 2 (Rama `capa-datos`)

## Contexto
Tras el ajuste de requerimiento para trabajar con **2 capas** y **2 integrantes**, el proyecto debía simplificarse de 3 nodos (`nodo-presentacion`, `nodo-negocio`, `nodo-datos`) a **2 nodos** reales en Docker Compose, asignando una rama de Git y un nodo Docker a cada integrante.

## Decisión
1. Reestructurar `docker-compose.yml` sobre la red `capas2_net` con **2 nodos**:
   - **Nodo 1 — `nodo-aplicacion`** (puerto `8000`, `NODE_ROLE=APLICACION`): ejecuta Django con Capa 1 (Presentación + Lógica de Negocio: `views.py`, `forms.py`, `templates/`, `services.py`) y expone `/api/capas/health/`.
   - **Nodo 2 — `nodo-datos`** (puerto `5432`, PostgreSQL 15): ejecuta la Capa 2 de Acceso a Datos y Persistencia (`models.py`, `repositories.py`, `migrations/`, volumen `postgres_data`).
2. Actualizar `eventos/layer_bridge.py` para ejecutar la lógica de negocio directamente en Capa 1 (`nodo-aplicacion`), registrar trazas hacia `nodo-datos` y verificar la conectividad en vivo contra PostgreSQL (`SELECT 1`) en `/arquitectura-nodos/`.
3. Dividir el repositorio Git en **2 ramas de trabajo por capa** antes de integrar en `main`:
   - `capa-aplicacion`: Miembro 1 (Vistas, Formularios, Templates, Servicios y `Dockerfile`).
   - `capa-datos`: Miembro 2 (Modelos, Repositorios, Migraciones, `seed_demo_data`, `settings.py` y `docker-compose.yml`).

## Consecuencias
- **Positivas**: Despliegue más simple, menor latencia (sin salto HTTP intermedio entre presentación y negocio), trazabilidad clara entre los 2 nodos y tolerancia a fallos observable si se detiene `nodo-datos`.
- **Negativas**: La Capa de Presentación y la de Lógica de Negocio comparten el mismo proceso/contenedor, aunque siguen separadas a nivel de módulos Python (`views.py` vs `services.py`).
