# Guion de Video de Evidencia (5 minutos totales)

## Parte 1: Despliegue en Docker y Módulos Funcionales (3 minutos)

1. **0:00 - 0:30 | Arranque en Docker (2 Nodos)**:
   - Mostrar terminal en la raíz del proyecto y ejecutar:
     ```bash
     docker compose up --build -d
     docker compose ps
     ```
   - Explicar que están corriendo los 2 contenedores (`nodo-aplicacion` y `nodo-datos`) y cargar datos de prueba:
     ```bash
     docker compose exec nodo-aplicacion python manage.py seed_demo_data
     ```
2. **0:30 - 1:15 | Módulo Equipo (GuiaEstudiante.md) y Sedes**:
   - Abrir `http://localhost:8000`.
   - Navegar a **Sedes** → crear o visualizar un escenario deportivo.
   - Navegar a **Equipos** → crear un nuevo equipo aplicando la estructura de `GuiaEstudiante.md` (nombre, sigla, deporte, ciudad, entrenador, fecha de fundación, estado).
3. **1:15 - 2:15 | Eventos y Calendario de Encuentros**:
   - Navegar a **Eventos → Calendario de Encuentros** → programar un encuentro entre dos equipos en una sede.
   - Mostrar la validación de negocio (que dos encuentros no se pueden solapar en la misma sede y horario, o que ambos equipos deben ser del mismo deporte).
   - Editar el encuentro para registrar un marcador final (`FINALIZADO`).
4. **2:15 - 3:00 | Check-in, Sanciones y Reportes**:
   - Ir a **Operación → Asistencia y Check-in**, emitir acreditación y presionar **Check-in**.
   - Ir a **Operación → Sanciones e Incidencias**, mostrar una sanción y su bloqueo/seguimiento.
   - Ir a **Reportes**, filtrar por evento, mostrar la tabla de posiciones actualizada y descargar el CSV.

---

## Parte 2: Simulación de 2 Miembros del Equipo en 2 Capas / 2 Nodos y Ramas Git (2 minutos adicionales)

1. **3:00 - 3:35 | Roles del Equipo por Capa, Rama y Nodo**:
   - Mostrar en GitHub (`https://github.com/Jean-IG23/2capaz`) o en `git branch -a` las ramas por integrante:
     - **Miembro 1 → Rama `capa-aplicacion` → `nodo-aplicacion` (Capa 1: Aplicación [Presentación + Lógica de Negocio] — Puerto 8000)**: `views.py`, `forms.py`, `templates/`, `services.py`.
     - **Miembro 2 → Rama `capa-datos` → `nodo-datos` (Capa 2: Acceso a Datos y Persistencia — Puerto 5432)**: `models.py`, `repositories.py`, `migrations/`, PostgreSQL 15.
   - Abrir `http://localhost:8000/arquitectura-nodos/` y mostrar ambos nodos `ONLINE`.
2. **3:35 - 4:25 | Flujo en Vivo entre los 2 Nodos**:
   - Abrir logs en paralelo en terminal:
     ```bash
     docker compose logs -f nodo-aplicacion nodo-datos
     ```
   - Crear un Equipo o hacer un Check-in desde el navegador (`nodo-aplicacion:8000`).
   - Mostrar en los logs cómo `nodo-aplicacion` valida la regla de negocio en Capa 1 (`services.py`) y persiste vía `Repository` en `nodo-datos` (PostgreSQL).
   - Recargar `/arquitectura-nodos/` para enseñar la tabla de **Trazabilidad en Tiempo Real entre Capas**.
3. **4:25 - 5:00 | Prueba de Aislamiento de Capas**:
   - Detener temporalmente el nodo de Capa 2 (Miembro 2):
     ```bash
     docker compose stop nodo-datos
     ```
   - Refrescar `/arquitectura-nodos/` para demostrar que `nodo-aplicacion` (Capa 1) sigue respondiendo en el puerto `8000`, pero detecta y reporta que `nodo-datos` (Capa 2) está `OFFLINE`.
   - Levantar nuevamente el nodo:
     ```bash
     docker compose start nodo-datos
     ```
   - Concluir mostrando `docker compose ps` con los 2 nodos `Up (healthy)`.
