# ADR-001: Adopción del Estilo Arquitectónico N-Capas (3 Capas)

- **Estado**: Aceptado
- **Fecha**: 2026-12-17
- **Decisores**: Equipo de Desarrollo (Miembro 1: Presentación, Miembro 2: Negocio, Miembro 3: Datos)

## Contexto
El Sistema de Eventos Deportivos requiere ser extensible hacia nuevos módulos (Equipos/Clubes, Sedes, Calendario de Encuentros, Control de Asistencia/Check-in, Sanciones e Incidencias, y Reportes) manteniendo separación clara de responsabilidades, mantenibilidad y división de trabajo por capa.

## Decisión
Adoptar una **Arquitectura en 3 Capas** estricta dentro de la aplicación `eventos`:
1. **Capa de Presentación**: `views.py`, `forms.py`, `urls.py`, `templates/eventos/`. No contiene reglas de negocio ni consultas SQL/ORM directas de escritura.
2. **Capa de Lógica de Negocio**: `services.py`. Contiene todas las reglas de negocio, validaciones de integridad de dominio y orquestación.
3. **Capa de Acceso a Datos**: `models.py` y `repositories.py`. Abstrae las operaciones CRUD y consultas optimizadas sobre Django ORM.

## Consecuencias
- **Positivas**: Cada miembro del equipo puede desarrollar, probar y desplegar su capa de manera independiente; se evita la duplicación de validaciones en vistas.
- **Negativas**: Requiere disciplina para no invocar `Model.objects` directamente desde `views.py` ni desde `services.py` (regla auditada en el Informe de Auditoría).
