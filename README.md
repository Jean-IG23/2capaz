# Sistema de Eventos Deportivos

Sistema web desarrollado con Django que implementa una **arquitectura en 2 capas** (Two-Tier) con el patrón MVC y Repository para la gestión de eventos deportivos, deportes, sedes, equipos, encuentros, check-in, sanciones y reportes.

## Arquitectura del Sistema (2 Capas)

El proyecto sigue una arquitectura en 2 capas bien definida, asignada a 2 integrantes (1 rama y 1 nodo Docker por capa):

```
┌───────────────────────────────────────────────────────────┐
│   Capa 1: Aplicación (Presentación + Lógica de Negocio)   │
│   Nodo: nodo-aplicacion (Puerto 8000)                     │
│   Rama: capa-aplicacion (Integrante 1)                    │
│   - Views / Forms / Templates (Presentación MVC)          │
│   - Services (Reglas de Negocio)                          │
└───────────────────────────────────────────────────────────┘
                            ↓
┌───────────────────────────────────────────────────────────┐
│   Capa 2: Acceso a Datos y Persistencia                   │
│   Nodo: nodo-datos (Puerto 5432 - PostgreSQL 15)          │
│   Rama: capa-datos (Integrante 2)                         │
│   - Models (Django ORM) & Migrations                      │
│   - Repositories (Data Access)                            │
└───────────────────────────────────────────────────────────┘
```

### Capas Implementadas

1. **Capa 1 — Aplicación (Presentación + Lógica de Negocio)** (`rama: capa-aplicacion`):
   - `views.py`, `urls.py`, `forms.py`, `templates/`: Interfaz web, formularios y controladores HTTP.
   - `services.py`, `layer_bridge.py`: Reglas de negocio, validaciones y orquestación.
   - `DeporteService`, `SedeService`, `EquipoService`, `ParticipanteService`, `EventoService`, `EncuentroService`, `AcreditacionService`, `SancionService`, `ReporteService`.

2. **Capa 2 — Acceso a Datos y Persistencia** (`rama: capa-datos`):
   - `models.py`, `migrations/`: Entidades relacionales en Django ORM y esquema PostgreSQL 15.
   - `repositories.py`: Repositorios que abstraen el acceso a la base de datos.
   - `DeporteRepository`, `SedeRepository`, `EquipoRepository`, `ParticipanteRepository`, `EventoRepository`, `EncuentroRepository`, `AcreditacionRepository`, `SancionRepository`, `ReporteRepository`.

## Características

- ✅ CRUD completo para **Deportes**, **Sedes / Escenarios deportivos**, **Equipos / Clubes**, **Eventos** y **Participantes**
- ✅ **Calendario y programación de encuentros** con validación de solapamientos por sede y registro de marcadores
- ✅ **Control de asistencia y acreditación (Check-in)** con códigos únicos y validación de sanciones activas
- ✅ **Gestión de sanciones e incidencias** con seguimiento de resoluciones
- ✅ **Reportes y estadísticas del evento** (tabla de posiciones, tasa de check-in, uso de sedes y exportación CSV)
- ✅ **Despliegue Docker en 2 Nodos** (`nodo-aplicacion`, `nodo-datos`) simulando 1 integrante por capa
- ✅ **División de Ramas Git por Capa** (`capa-aplicacion` y `capa-datos` integradas en `main`)
- ✅ **ADRs e Informe de Auditoría de ADRs** en `docs/adr/` y `docs/INFORME_AUDITORIA_ADR.md`
- ✅ **Guion de Video de Evidencia** en `GUION_VIDEO.md`
- ✅ Pipeline CI/CD con GitHub Actions

## Despliegue en Docker (2 Capas / 2 Nodos)

```bash
docker compose up --build -d
docker compose exec nodo-aplicacion python manage.py seed_demo_data
```

- **Nodo 1 - Capa de Aplicación (`nodo-aplicacion`)**: http://localhost:8000 (Panel 2 Capas: http://localhost:8000/arquitectura-nodos/ | Salud API: http://localhost:8000/api/capas/health/)
- **Nodo 2 - Capa de Datos (`nodo-datos`)**: PostgreSQL 15 en puerto `5432`

## División de Ramas por Integrante

- `capa-aplicacion` (Integrante 1 — Capa 1): `views.py`, `forms.py`, `urls.py`, `services.py`, `layer_bridge.py`, `api_negocio.py`, `templates/`, `static/`, `Dockerfile`.
- `capa-datos` (Integrante 2 — Capa 2): `models.py`, `repositories.py`, `migrations/`, `admin.py`, `seed_demo_data.py`, `settings.py`, `docker-compose.yml`, `requirements.txt`.
- `main`: Rama principal con ambas capas integradas.

## Modelos de Datos

### Deporte
- `id`: Identificador único
- `nombre`: Nombre del deporte (único)
- `descripcion`: Descripción del deporte
- `fecha_creacion`: Fecha de creación del registro

### Evento
- `id`: Identificador único
- `nombre`: Nombre del evento
- `deporte`: Relación ForeignKey con Deporte
- `fecha`: Fecha y hora del evento
- `lugar`: Lugar donde se realiza el evento
- `descripcion`: Descripción del evento
- `participantes`: Relación Many-to-Many con Participante (a través de EventoParticipante)
- `fecha_creacion`: Fecha de creación del registro

### Participante
- `id`: Identificador único
- `nombre`: Nombre del participante
- `apellido`: Apellido del participante
- `email`: Email del participante (único)
- `telefono`: Teléfono del participante (opcional)
- `fecha_creacion`: Fecha de creación del registro

### EventoParticipante
- Tabla intermedia para la relación Many-to-Many entre Evento y Participante
- `evento`: Relación ForeignKey con Evento
- `participante`: Relación ForeignKey con Participante
- `fecha_inscripcion`: Fecha de inscripción
- `numero_inscripcion`: Número de inscripción (opcional)

## Requisitos

- Python 3.9 o superior
- Django 4.2.27
- SQLite (incluido en Python)

## Instalación

1. Clonar el repositorio:
```bash
git clone <url-del-repositorio>
cd arquitecturaCapas
```

2. Crear un entorno virtual:
```bash
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. Instalar dependencias:
```bash
pip install -r requirements.txt
```

4. Ejecutar migraciones:
```bash
python manage.py migrate
```

5. Crear un superusuario (opcional):
```bash
python manage.py createsuperuser
```

6. Ejecutar el servidor de desarrollo:
```bash
python manage.py runserver
```

7. Acceder a la aplicación:
   - Aplicación web: http://127.0.0.1:8000/
   - Panel de administración: http://127.0.0.1:8000/admin/

## Estructura del Proyecto

```
arquitecturaCapas/
├── manage.py
├── requirements.txt
├── README.md
├── eventos_deportivos/          # Proyecto Django principal
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── eventos/                     # Aplicación Django
│   ├── models.py                # Capa de Acceso a Datos - Models
│   ├── repositories.py          # Capa de Acceso a Datos - Repositories
│   ├── services.py              # Capa de Lógica de Negocio
│   ├── views.py                 # Capa de Presentación - Controllers
│   ├── forms.py                 # Formularios Django
│   ├── urls.py                  # URLs de la aplicación
│   ├── admin.py                 # Configuración del admin
│   └── templates/               # Capa de Presentación - Views (Templates)
│       └── eventos/
│           ├── base.html
│           ├── home.html
│           ├── lista_deportes.html
│           ├── crear_deporte.html
│           ├── detalle_deporte.html
│           ├── lista_eventos.html
│           ├── crear_evento.html
│           ├── detalle_evento.html
│           ├── lista_participantes.html
│           └── crear_participante.html
├── static/                      # Archivos estáticos
│   └── css/
│       └── style.css
└── .github/                     # GitHub Actions workflows
    └── workflows/
        └── ci.yml               # Pipeline de CI/CD
```

## Reglas de Negocio Implementadas

### Deportes
- El nombre del deporte debe ser único
- No se puede eliminar un deporte que tenga eventos asociados

### Participantes
- El email debe ser único
- El email debe tener un formato válido
- Nombre y apellido son obligatorios

### Eventos
- No se pueden crear eventos en el pasado
- No se puede cambiar la fecha de un evento al pasado
- No se pueden inscribir participantes a eventos pasados
- Un participante no puede estar inscrito dos veces en el mismo evento

## Flujo de Datos

```
Usuario → View (Controller) → Service (Business Logic) → Repository (Data Access) → Model (Database)
         ↓
      Template (View) ← Response
```

## CI/CD

El proyecto incluye un pipeline de GitHub Actions (`.github/workflows/ci.yml`) que ejecuta:

- **Lint**: Verificación de código Python con flake8
- **Tests**: Ejecución de tests unitarios de Django
- **Migrations Check**: Verificación de migraciones
- **Security Scan**: Escaneo de vulnerabilidades en dependencias
- **Build**: Verificación de construcción exitosa

## Tecnologías Utilizadas

- **Backend**: Django 4.2.27
- **Base de Datos**: SQLite
- **Frontend**: HTML5, CSS3, Bootstrap 5.3
- **CI/CD**: GitHub Actions
- **Python**: 3.9+

## Autor

@xavicrip

## Licencia

Este proyecto es de uso educativo.

