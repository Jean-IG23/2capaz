# ADR-002: Patrón Repository sobre Django ORM

- **Estado**: Aceptado
- **Fecha**: 2026-12-17
- **Decisores**: Miembro 3 (Capa de Acceso a Datos) y Arquitecto de Software

## Contexto
Django acopla por defecto los controladores (`ListView`, `CreateView`, `DetailView`) directamente con los modelos (`Model.objects`), lo que dificulta aislar la capa de datos cuando se escala o audita una arquitectura N-Capas.

## Decisión
Encapsular todo acceso a persistencia en clases `*Repository` en `eventos/repositories.py` (`DeporteRepository`, `SedeRepository`, `EquipoRepository`, `ParticipanteRepository`, `EventoRepository`, `EncuentroRepository`, `AcreditacionRepository`, `SancionRepository`, `ReporteRepository`), optimizando relaciones mediante `select_related` y `prefetch_related`.

## Consecuencias
- **Positivas**: La capa de negocio (`services.py`) no depende de detalles de consulta SQL/ORM; facilita pruebas unitarias y migración de motor de base de datos (SQLite → PostgreSQL).
- **Negativas**: Ligero incremento de código repetitivo (boilerplate) entre modelos y servicios; mitigado mediante métodos reutilizables en los repositorios.
