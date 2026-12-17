# ADR-005: Control de Sanciones e Incidencias Integrado al Check-in (Acreditación)

- **Estado**: Aceptado
- **Fecha**: 2026-12-17
- **Decisores**: Miembro 2 (Capa de Lógica de Negocio)

## Contexto
Los módulos de Control de Asistencia (Check-in) y Gestión de Sanciones e Incidencias no pueden operar de forma aislada: un participante expulsado o suspendido no debe poder acreditarse ni ingresar a un encuentro.

## Decisión
Centralizar en `AcreditacionService` y `SancionService` (Capa 2) las reglas cruzadas:
1. Bloqueo automático de acreditación y de `realizar_checkin` si `SancionRepository.get_activas_bloqueantes_participante()` detecta una sanción `ACTIVA` de tipo `SUSPENSION` o `EXPULSION` vigente.
2. Generación automática de `codigo_acreditacion` único (`ACR-E<evento>-P<participante>`) y control de unicidad por participante/evento/encuentro.
3. Transición automática de estado de `Equipo` a `SUSPENDIDO` cuando recibe una sanción activa de suspensión/expulsión, impidiendo su programación en nuevos encuentros hasta que la sanción pase a `CUMPLIDA` o `ANULADA`.

## Consecuencias
- **Positivas**: Garantiza integridad reglamentaria desde la capa de negocio sin duplicar lógica en las vistas.
- **Negativas**: Exige mantener actualizados los estados y fechas de fin de suspensión en `SancionIncidencia`.
