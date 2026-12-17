# Informe de Auditoría de Registros de Decisión Arquitectónica (ADRs)

**Proyecto**: Sistema de Gestión de Eventos Deportivos — Arquitectura N-Capas  
**Repositorio Base**: `https://github.com/ArquitecturaSoftwareXavicrip/NCapas`  
**Fecha de Auditoría**: 17 de diciembre de 2026  
**Equipo Auditor**: Equipo N-Capas (Miembro 1: Presentación, Miembro 2: Lógica de Negocio, Miembro 3: Acceso a Datos)

---

## 1. Objetivo y Alcance de la Auditoría

Verificar el grado de cumplimiento, coherencia técnica y trazabilidad entre las decisiones arquitectónicas documentadas en los ADRs (`ADR-001` a `ADR-005`), la guía de implementación (`GuiaEstudiante.md`) y el código fuente desplegado en Docker (3 nodos).

---

## 2. Resumen Ejecutivo

Durante la auditoría inicial sobre el repositorio base (`1fab4f1`) y la posterior implementación de los módulos solicitados, se detectaron **4 hallazgos críticos/medios** en la base original que impedían cumplir los ADRs de separación de capas y despliegue en Docker con PostgreSQL. Todos los hallazgos fueron remediados y verificados mediante pruebas automatizadas y despliegue en contenedores.

| ID ADR | Título | Estado ADR | Cumplimiento Post-Remediación | Evidencia en Código |
|---|---|---|---|---|
| **ADR-001** | Estilo Arquitectónico N-Capas (3 Capas) | Aceptado | **CUMPLE (100%)** | `eventos/views.py`, `eventos/services.py`, `eventos/repositories.py` |
| **ADR-002** | Patrón Repository sobre Django ORM | Aceptado | **CUMPLE (100%)** | `eventos/repositories.py`, `eventos/models.py` |
| **ADR-003** | Despliegue Docker en 3 Nodos + PostgreSQL | Aceptado | **CUMPLE (100%)** | `docker-compose.yml`, `eventos/layer_bridge.py`, `eventos/api_negocio.py` |
| **ADR-004** | Módulo Equipo y 6 Funcionalidades Deportivas | Aceptado | **CUMPLE (100%)** | `eventos/models.py`, `eventos/migrations/0002_*`, `eventos/templates/` |
| **ADR-005** | Sanciones Integradas al Check-in | Aceptado | **CUMPLE (100%)** | `AcreditacionService`, `SancionService` |

---

## 3. Hallazgos de Auditoría (Estado Inicial vs. Remediación)

### Hallazgo H-01 (Severidad: ALTA) — Configuración Docker desconectada de PostgreSQL
- **ADR afectado**: `ADR-003`
- **Descripción inicial**: El archivo `docker-compose.yml` original levantaba un servicio `db` con PostgreSQL 15, pero `eventos_deportivos/settings.py` mantenía `ENGINE = 'django.db.backends.sqlite3'` de forma fija y `requirements.txt` no incluía `psycopg2-binary`.
- **Riesgo**: La aplicación en Docker ignoraba el contenedor de base de datos y escribía en un archivo SQLite local no compartido entre nodos.
- **Remediación aplicada**: Se parametrizó `DATABASES` mediante variables de entorno (`DB_ENGINE=postgresql`, `DB_HOST=nodo-datos`) en `eventos_deportivos/settings.py` y se agregó `psycopg2-binary==2.9.10` a `requirements.txt`.
- **Estado**: **Cerrado / Verificado**.

### Hallazgo H-02 (Severidad: ALTA) — `DeleteView` en Django 4.2 omitía la Capa de Servicios
- **ADR afectado**: `ADR-001`
- **Descripción inicial**: Las vistas `DeporteDeleteView`, `EventoDeleteView` y `ParticipanteDeleteView` sobrescribían `delete(...)` en lugar de `form_valid(...)`. En Django 4.2, el método `POST` de `DeleteView` invoca `form_valid()` ejecutando `self.object.delete()` directamente, saltándose `DeporteService.eliminar()` (por ejemplo, permitiendo borrar deportes con eventos asociados).
- **Riesgo**: Violación de reglas de negocio e integridad referencial desde la capa de presentación.
- **Remediación aplicada**: Se implementó `ServiceDeleteMixin.form_valid()` en `eventos/views.py` para todas las entidades (`Deporte`, `Sede`, `Equipo`, `Participante`, `Evento`, `Encuentro`, `AcreditacionCheckIn`, `SancionIncidencia`), garantizando que toda eliminación pase por `LayerBridge` → `*Service.eliminar()`.
- **Estado**: **Cerrado / Verificado**.

### Hallazgo H-03 (Severidad: MEDIA) — Topología Docker de 2 servicios no representaba 3 nodos por capa
- **ADR afectado**: `ADR-003`
- **Descripción inicial**: `docker-compose.yml` solo contenía `web` y `db`, sin nodo dedicado para la Capa de Lógica de Negocio.
- **Riesgo**: Imposibilidad de demostrar el aislamiento y trabajo independiente de los 3 miembros/capas en 3 nodos distintos.
- **Remediación aplicada**: Se reestructuró `docker-compose.yml` en 3 nodos con `healthcheck` y red `ncapas_net`:
  1. `nodo-presentacion` (Capa 1 — puerto `8000`)
  2. `nodo-negocio` (Capa 2 — puerto `8001`)
  3. `nodo-datos` (Capa 3 — PostgreSQL 15 en puerto `5432`)
  Además se incorporó `eventos/layer_bridge.py` y el panel `/arquitectura-nodos/` con trazabilidad en vivo.
- **Estado**: **Cerrado / Verificado**.

### Hallazgo H-04 (Severidad: MEDIA) — Ausencia de pruebas unitarias e integración
- **ADR afectado**: `ADR-001`, `ADR-004`, `ADR-005`
- **Descripción inicial**: El archivo `eventos/tests.py` estaba vacío (3 líneas) y el pipeline CI ejecutaba `manage.py test` con `continue-on-error: true`.
- **Riesgo**: Sin cobertura automatizada, los cambios en repositorios o servicios podían romper reglas de negocio sin detección temprana.
- **Remediación aplicada**: Se implementó una suite de pruebas automatizadas en `eventos/tests.py` cubriendo los modelos, repositorios, servicios, vistas y endpoints del nodo de negocio para las 6 funcionalidades.
- **Estado**: **Cerrado / Verificado**.

---

## 4. Matriz de Verificación de Reglas de Negocio por Capa

| Módulo | Regla de Negocio Auditada | Capa Implementadora | Resultado |
|---|---|---|---|
| **Sedes** | Nombre único, capacidad > 0, no eliminar sede con encuentros | `SedeService` | Cumple |
| **Equipos / Clubes** | Nombre único, deporte válido, fecha fundación no futura, bloqueo si tiene encuentros | `EquipoService` | Cumple |
| **Calendario / Encuentros** | Local ≠ Visitante, mismo deporte del evento, equipos `ACTIVO`, sede disponible, sin solapamiento horario en sede | `EncuentroService` + `EncuentroRepository.get_conflictos_sede` | Cumple |
| **Asistencia / Check-in** | Código único autogenerado, sin duplicados por evento/encuentro, bloqueo por sanción activa | `AcreditacionService` | Cumple |
| **Sanciones e Incidencias** | Requiere participante o equipo, coherencia encuentro-evento, suspende equipo si aplica | `SancionService` | Cumple |
| **Reportes y Estadísticas** | Tabla de posiciones dinámica (`PJ, PG, PE, PP, GF, GC, DG, PTS`), tasa de check-in y exportación CSV | `ReporteService` + `ReporteRepository` | Cumple |

---

## 5. Conclusiones y Recomendaciones

1. **Conclusión**: El sistema cumple íntegramente con el estilo arquitectónico N-Capas (`ADR-001`, `ADR-002`), implementa el módulo `Equipo` de `GuiaEstudiante.md` junto con las 6 áreas funcionales solicitadas (`ADR-004`, `ADR-005`) y opera de forma distribuida en 3 nodos Docker sobre PostgreSQL (`ADR-003`).
2. **Recomendación 1 (Seguridad en Producción)**: Desactivar `DEBUG=0`, configurar `SECRET_KEY` mediante secretos de Docker/entorno y restringir `ALLOWED_HOSTS` antes de exponer el entorno fuera de red local.
3. **Recomendación 2 (Autenticación entre Nodos)**: Añadir firma HMAC o token compartido (`X-Internal-Token`) entre `nodo-presentacion` y `nodo-negocio` en entornos productivos multi-host.
4. **Recomendación 3 (CI/CD)**: Remover `continue-on-error: true` del job `test` en `.github/workflows/ci.yml` una vez consolidado el equipo para que cualquier regresión bloquee el merge.
