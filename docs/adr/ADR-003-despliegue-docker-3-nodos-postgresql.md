# ADR-003: Despliegue Inicial en Docker con Simulación en 3 Nodos y PostgreSQL

- **Estado**: Superado por [ADR-006](ADR-006-arquitectura-dos-capas-y-ramas.md)
- **Fecha**: 2026-12-17
- **Decisores**: Equipo de Desarrollo

## Contexto
El archivo `docker-compose.yml` original definía 2 servicios (`web` y `db`), mientras `settings.py` seguía apuntando a SQLite y `requirements.txt` carecía de `psycopg2-binary`. Inicialmente se propuso un despliegue de 3 nodos (`nodo-presentacion`, `nodo-negocio`, `nodo-datos`) para simular 3 integrantes.

## Decisión Histórica
Se parametrizó `settings.py` para usar **PostgreSQL 15** en Docker (`DB_ENGINE=postgresql`), se agregó `psycopg2-binary` y se probaron 3 contenedores (`nodo-presentacion`, `nodo-negocio`, `nodo-datos`).

## Motivo de Sustitución
Al redefinirse el alcance del proyecto a **2 capas** y **2 integrantes** (uno por capa/rama), mantener un tercer nodo HTTP intermedio (`nodo-negocio` en el puerto 8001) dejó de corresponder al estilo arquitectónico objetivo. Esta decisión queda reemplazada por **ADR-006**.
