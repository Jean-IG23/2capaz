# Informe de Auditoría de Registros de Decisión Arquitectónica (ADRs)

**Proyecto**: Sistema de Gestión de Eventos Deportivos — Arquitectura en 2 Capas  
**Repositorio Base**: `https://github.com/ArquitecturaSoftwareXavicrip/NCapas`  
**Repositorio del Equipo**: `https://github.com/Jean-IG23/2capaz`  
**Fecha de Auditoría**: 17 de diciembre de 2026  
**Equipo Auditor**: Equipo 2-Capas (Miembro 1: Capa de Aplicación [`capa-aplicacion`], Miembro 2: Capa de Datos [`capa-datos`])

---

## 1. Objetivo y Alcance de la Auditoría

Verificar el grado de cumplimiento, coherencia técnica y trazabilidad entre las decisiones arquitectónicas documentadas en los ADRs (`ADR-001` a `ADR-006`), la guía de implementación (`GuiaEstudiante.md`), la división de ramas por integrante y el código fuente desplegado en Docker (2 nodos).

---

## 2. Resumen Ejecutivo

Durante la auditoría inicial sobre el repositorio base y la posterior transición de **3 capas / 3 nodos** a **2 capas / 2 nodos**, se consolidaron las decisiones en los ADRs `ADR-001` a `ADR-006`. Todos los hallazgos fueron remediados y verificados en la configuración de código, Docker y pruebas automatizadas.

| ID ADR | Título | Estado ADR | Cumplimiento Actual | Evidencia en Código |
|---|---|---|---|---|
| **ADR-001** | Estilo Arquitectónico N-Capas (2 Capas) | Aceptado | **CUMPLE (100%)** | `eventos/views.py`, `eventos/services.py`, `eventos/repositories.py` |
| **ADR-002** | Patrón Repository sobre Django ORM | Aceptado | **CUMPLE (100%)** | `eventos/repositories.py`, `eventos/models.py` |
| **ADR-003** | Despliegue Inicial en 3 Nodos + PostgreSQL | Superado por ADR-006 | **REEMPLAZADO** | Sustituido por topología de 2 nodos (`ADR-006`) |
| **ADR-004** | Módulo Equipo y 6 Funcionalidades Deportivas | Aceptado | **CUMPLE (100%)** | `eventos/models.py`, `eventos/migrations/0002_*`, `eventos/templates/` |
| **ADR-005** | Sanciones Integradas al Check-in | Aceptado | **CUMPLE (100%)** | `AcreditacionService`, `SancionService` |
| **ADR-006** | Despliegue Docker en 2 Nodos y Ramas por Capa | Aceptado | **CUMPLE (100%)** | `docker-compose.yml`, `eventos/layer_bridge.py`, `eventos/templates/eventos/arquitectura_nodos.html` |

---

## 3. Hallazgos de Auditoría (Estado Inicial vs. Remediación)

### Hallazgo H-01 (Severidad: ALTA) — Configuración Docker desconectada de PostgreSQL
- **ADR afectado**: `ADR-003` / `ADR-006`
- **Descripción inicial**: El archivo `docker-compose.yml` original levantaba un servicio `db` con PostgreSQL 15, pero `eventos_deportivos/settings.py` mantenía `ENGINE = 'django.db.backends.sqlite3'` de forma fija y `requirements.txt` no incluía `psycopg2-binary`.
- **Riesgo**: La aplicación en Docker ignoraba el contenedor de base de datos y escribía en un archivo SQLite local.
- **Remediación aplicada**: Se parametrizó `DATABASES` mediante variables de entorno (`DB_ENGINE=postgresql`, `DB_HOST=nodo-datos`) en `eventos_deportivos/settings.py` y se agregó `psycopg2-binary==2.9.10` a `requirements.txt`.
- **Estado**: **Cerrado / Verificado**.

### Hallazgo H-02 (Severidad: ALTA) — `DeleteView` en Django 4.2 omitía la Capa de Servicios
- **ADR afectado**: `ADR-001`
- **Descripción inicial**: Las vistas `DeporteDeleteView`, `EventoDeleteView` y `ParticipanteDeleteView` sobrescribían `delete(...)` en lugar de `form_valid(...)`. En Django 4.2, el método `POST` de `DeleteView` invoca `form_valid()` ejecutando `self.object.delete()` directamente, saltándose `DeporteService.eliminar()`.
- **Riesgo**: Violación de reglas de negocio e integridad referencial desde la capa de presentación.
- **Remediación aplicada**: Se implementó `ServiceDeleteMixin.form_valid()` en `eventos/views.py` para todas las entidades (`Deporte`, `Sede`, `Equipo`, `Participante`, `Evento`, `Encuentro`, `AcreditacionCheckIn`, `SancionIncidencia`), garantizando que toda eliminación pase por `LayerBridge` → `*Service.eliminar()`.
- **Estado**: **Cerrado / Verificado**.

### Hallazgo H-03 (Severidad: MEDIA) — Adecuación de Topología Docker de 3 Nodos a 2 Capas (2 Nodos)
- **ADR afectado**: `ADR-003`, `ADR-006`
- **Descripción**: Al pasar de un equipo de 3 capas a **2 capas** con **2 integrantes**, el nodo HTTP intermedio `nodo-negocio` (puerto `8001`) resultaba redundante frente a una arquitectura 2-Tier.
- **Riesgo**: Desalineación entre la arquitectura documentada, las ramas de Git (`capa-aplicacion`, `capa-datos`) y el despliegue real en Docker.
- **Remediación aplicada**: Se reestructuró `docker-compose.yml` en **2 nodos** con `healthcheck` y red `capas2_net`:
  1. `nodo-aplicacion` (Capa 1: Presentación + Lógica de Negocio — puerto `8000`, rama `capa-aplicacion`)
  2. `nodo-datos` (Capa 2: Acceso a Datos / PostgreSQL 15 — puerto `5432`, rama `capa-datos`)
  Además se actualizó `eventos/layer_bridge.py` y el panel `/arquitectura-nodos/` para reflejar los 2 nodos y sus trazas hacia PostgreSQL.
- **Estado**: **Cerrado / Verificado**.

### Hallazgo H-04 (Severidad: MEDIA) — Cobertura de Pruebas Automatizadas
- **ADR afectado**: `ADR-001`, `ADR-004`, `ADR-005`, `ADR-006`
- **Descripción inicial**: El archivo `eventos/tests.py` estaba vacío en el proyecto base.
- **Remediación aplicada**: Se mantuvo la suite de pruebas en `eventos/tests.py` cubriendo los modelos, repositorios, servicios, vistas y endpoint `/api/capas/health/` para las 6 funcionalidades y la arquitectura de 2 capas.
- **Estado**: **Cerrado / Verificado**.

---

## 4. Matriz de Verificación de Reglas de Negocio por Capa

| Módulo | Regla de Negocio Auditada | Capa Implementadora | Resultado |
|---|---|---|---|
| **Sedes** | Nombre único, capacidad > 0, no eliminar sede con encuentros | Capa 1 (`SedeService`) → Capa 2 (`SedeRepository`) | Cumple |
| **Equipos / Clubes** | Nombre único, deporte válido, fecha fundación no futura, bloqueo si tiene encuentros | Capa 1 (`EquipoService`) → Capa 2 (`EquipoRepository`) | Cumple |
| **Calendario / Encuentros** | Local ≠ Visitante, mismo deporte del evento, equipos `ACTIVO`, sede disponible, sin solapamiento horario | Capa 1 (`EncuentroService`) → Capa 2 (`EncuentroRepository`) | Cumple |
| **Asistencia / Check-in** | Código único autogenerado, sin duplicados por evento/encuentro, bloqueo por sanción activa | Capa 1 (`AcreditacionService`) → Capa 2 (`AcreditacionRepository`) | Cumple |
| **Sanciones e Incidencias** | Requiere participante o equipo, coherencia encuentro-evento, suspende equipo si aplica | Capa 1 (`SancionService`) → Capa 2 (`SancionRepository`) | Cumple |
| **Reportes y Estadísticas** | Tabla de posiciones dinámica (`PJ, PG, PE, PP, GF, GC, DG, PTS`), tasa de check-in y exportación CSV | Capa 1 (`ReporteService`) → Capa 2 (`ReporteRepository`) | Cumple |

---

## 5. Conclusiones y Recomendaciones

1. **Conclusión**: El sistema cumple íntegramente con la **Arquitectura en 2 Capas** (`ADR-001`, `ADR-002`, `ADR-006`), implementa el módulo `Equipo` de `GuiaEstudiante.md` junto con las 6 áreas funcionales solicitadas (`ADR-004`, `ADR-005`) y opera en Docker en 2 nodos (`nodo-aplicacion` y `nodo-datos`) alineados con las ramas `capa-aplicacion` y `capa-datos`.
2. **Recomendación 1 (Seguridad en Producción)**: Desactivar `DEBUG=0`, configurar `SECRET_KEY` mediante secretos de entorno y restringir `ALLOWED_HOSTS` antes de desplegar fuera de red local.
3. **Recomendación 2 (CI/CD)**: Mantener la ejecución de `ci.yml` en `main`, `capa-aplicacion` y `capa-datos`, y remover `continue-on-error: true` del job `test` para bloquear merges con regresiones.
