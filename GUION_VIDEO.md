# Guion de Video de Evidencia (5 minutos totales)

## Parte 1: Despliegue en Docker y Módulos Funcionales (3 minutos)

1. **0:00 - 0:30 | Arranque en Docker**:
   - Mostrar terminal en la raíz del proyecto y ejecutar:
     ```bash
     docker compose up --build -d
     docker compose ps
     ```
   - Explicar que están corriendo los contenedores y opcionalmente cargar datos de prueba:
     ```bash
     docker compose exec nodo-negocio python manage.py seed_demo_data
     ```
2. **0:30 - 1:15 | Módulo Equipo (GuiaEstudiante.md) y Sedes**:
   - Abrir `http://localhost:8000`.
   - Navegar a **Sedes** → crear o visualizar un escenario deportivo.
   - Navegar a **Equipos** → crear un nuevo equipo aplicando la estructura de `GuiaEstudiante.md` (nombre, sigla, deporte, ciudad, entrenador, fecha de fundación, estado).
3. **1:15 - 2:15 | Eventos y Calendario de Encuentros**:
   - Navegar a **Eventos → Calendario de Encuentros** → programar un encuentro entre dos equipos en una sede.
   - Mostrar la validación de negocio (por ejemplo, que dos encuentros no se pueden solapar en la misma sede y horario, o que ambos equipos deben ser del mismo deporte).
   - Editar el encuentro para registrar un marcador final (`FINALIZADO`).
4. **2:15 - 3:00 | Check-in, Sanciones y Reportes**:
   - Ir a **Operación → Asistencia y Check-in**, emitir acreditación y presionar **Check-in**.
   - Ir a **Operación → Sanciones e Incidencias**, mostrar una sanción y su bloqueo/seguimiento.
   - Ir a **Reportes**, filtrar por evento, mostrar la tabla de posiciones actualizada y descargar el CSV.

---

## Parte 2: Simulación de 3 Miembros del Equipo en 3 Nodos (2 minutos adicionales)

1. **3:00 - 3:35 | Roles del Equipo por Capa y Nodo**:
   - Abrir `http://localhost:8000/arquitectura-nodos/` y mostrar en pantalla los 3 nodos activos:
     - **Miembro 1 → `nodo-presentacion` (Capa 1: Presentación - Puerto 8000)**: `views.py`, `forms.py`, `templates/`.
     - **Miembro 2 → `nodo-negocio` (Capa 2: Lógica de Negocio - Puerto 8001)**: `services.py`, `api_negocio.py`.
     - **Miembro 3 → `nodo-datos` (Capa 3: Acceso a Datos - Puerto 5432)**: `models.py`, `repositories.py`, PostgreSQL 15.
2. **3:35 - 4:25 | Flujo en Vivo entre los 3 Nodos**:
   - Abrir logs en paralelo en terminal:
     ```bash
     docker compose logs -f nodo-presentacion nodo-negocio
     ```
   - Crear un Equipo o hacer un Check-in desde el navegador (`nodo-presentacion:8000`).
   - Mostrar en los logs cómo `nodo-presentacion` envía un `POST http://nodo-negocio:8001/api/negocio/dispatch/`, `nodo-negocio` valida las reglas de negocio y escribe vía `Repository` en `nodo-datos` (PostgreSQL).
   - Recargar `/arquitectura-nodos/` para enseñar la tabla de **Trazabilidad en Tiempo Real entre Capas**.
3. **4:25 - 5:00 | Prueba de Aislamiento de Capas**:
   - Detener temporalmente el nodo del Miembro 2:
     ```bash
     docker compose stop nodo-negocio
     ```
   - Refrescar `/arquitectura-nodos/` o intentar crear un registro para demostrar que `nodo-presentacion` sigue respondiendo en el puerto 8000 pero reporta que `nodo-negocio` está `OFFLINE`.
   - Levantar nuevamente el nodo:
     ```bash
     docker compose start nodo-negocio
     ```
   - Concluir mostrando `docker compose ps` con los 3 nodos `Up (healthy)`.
