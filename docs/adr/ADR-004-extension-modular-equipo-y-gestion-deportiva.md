# ADR-004: Implementación del Módulo Equipo y Extensión de Funcionalidades Deportivas

- **Estado**: Aceptado
- **Fecha**: 2026-12-17
- **Decisores**: Miembro 1, Miembro 2 y Miembro 3

## Contexto
La `GuiaEstudiante.md` especifica la incorporación de la entidad `Equipo`, y los requerimientos funcionales exigen cubrir el ciclo completo del evento deportivo: Sedes/Escenarios, Equipos/Clubes, Calendario de Encuentros, Control de Asistencia/Check-in, Sanciones/Incidencias y Reportes/Estadísticas.

## Decisión
Extender la aplicación `eventos` respetando estrictamente el orden de capas definido en `GuiaEstudiante.md` (Model → Repository → Service → Form → View → URL → Template → Admin) para los módulos:
- `Sede` (gestión de escenarios deportivos y aforo)
- `Equipo` (entidad base de la guía ampliada con `sigla`, `entrenador`, `estado` y relación opcional con `Participante`)
- `Encuentro` (programación en calendario con detección de conflictos de horario en la misma sede, validación de deporte común entre equipos y evento, y registro de marcadores)
- `ReporteService` (cálculo dinámico de tabla de posiciones `PJ/PG/PE/PP/GF/GC/DG/PTS`, ocupación de sedes y exportación CSV)

## Consecuencias
- **Positivas**: Cohesión completa del dominio deportivo dentro de una única aplicación modularizada por capas y sin romper rutas o modelos previos.
- **Negativas**: Aumento del número de migraciones (`0002_*`) y plantillas HTML.
