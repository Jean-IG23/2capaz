# ADR-001: Adopción del Estilo Arquitectónico N-Capas (Actualizado a 2 Capas)

- **Estado**: Aceptado (Actualizado a 2 Capas)
- **Fecha**: 2026-12-17
- **Decisores**: Equipo de Desarrollo (Miembro 1: Aplicación [Presentación + Negocio], Miembro 2: Acceso a Datos y Persistencia)

## Contexto
El Sistema de Eventos Deportivos requiere ser extensible hacia nuevos módulos (Equipos/Clubes, Sedes, Calendario de Encuentros, Control de Asistencia/Check-in, Sanciones e Incidencias, y Reportes) manteniendo separación clara de responsabilidades. Inicialmente se planteó una división en 3 capas, pero por requerimiento de alcance del equipo de 2 integrantes se consolidó en una **Arquitectura en 2 Capas** (Two-Tier).

## Decisión
Adoptar una **Arquitectura en 2 Capas** dentro de la aplicación `eventos`:
1. **Capa 1 — Capa de Aplicación (Presentación + Lógica de Negocio)**: `views.py`, `forms.py`, `urls.py`, `templates/eventos/`, `services.py`, `layer_bridge.py`. Maneja la interfaz web, validaciones de entrada, reglas de negocio y orquestación.
2. **Capa 2 — Capa de Acceso a Datos y Persistencia**: `models.py`, `repositories.py`, `migrations/` y PostgreSQL 15. Abstrae las operaciones CRUD, relaciones y consultas optimizadas sobre Django ORM.

## Consecuencias
- **Positivas**: Cada uno de los 2 integrantes mantiene su propia capa en una rama dedicada (`capa-aplicacion` y `capa-datos`); se conserva la separación lógica interna entre vistas, servicios y repositorios sin sobrecarga de red innecesaria.
- **Negativas**: Requiere disciplina para que `views.py` siga delegando reglas de negocio a `services.py` y estos consuman únicamente `repositories.py`.
