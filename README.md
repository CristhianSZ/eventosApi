# EventHub API

API RESTful para la gestion de eventos, construida con **FastAPI**, **SQLAlchemy** y principios **HATEOAS** (Hypermedia as the Engine of Application State). Permite crear, consultar, actualizar y eliminar eventos, asi como gestionar asistentes y comentarios asociados a cada evento.

> Proyecto desarrollado como pieza de portafolio backend.

---

## Tabla de Contenidos

- [Tecnologias](#tecnologias)
- [Arquitectura del Proyecto](#arquitectura-del-proyecto)
- [Modelo de Datos](#modelo-de-datos)
- [Endpoints de la API](#endpoints-de-la-api)
- [HATEOAS](#hateoas)
- [Paginacion](#paginacion)
- [Instalacion y Ejecucion](#instalacion-y-ejecucion)
- [Ejemplos de Uso](#ejemplos-de-uso)
- [Nota sobre el Frontend](#nota-sobre-el-frontend)

---

## Tecnologias

| Tecnologia | Rol |
|---|---|
| **Python 3.10+** | Lenguaje principal |
| **FastAPI** | Framework web asincrono para construir la API |
| **SQLAlchemy 2.0** | ORM para modelado y operaciones de base de datos |
| **Pydantic 2.x** | Validacion de datos y serializacion de esquemas |
| **SQLite** | Base de datos embebida (`eventhub.db`) |
| **Uvicorn** | Servidor ASGI de alto rendimiento |

---

## Arquitectura del Proyecto

```
eventosApi/
├── main.py               # Punto de entrada de la aplicacion FastAPI
├── database.py           # Configuracion de SQLAlchemy y gestion de sesiones
├── models.py             # Modelos ORM (Evento, Asistente, Comentario)
├── schemas.py            # Esquemas Pydantic (request/response)
├── requirements.txt      # Dependencias del proyecto
├── eventhub.db           # Base de datos SQLite
├── routes/
│   ├── eventos.py        # CRUD completo de eventos
│   ├── asistentes.py     # Registro y listado de asistentes
│   └── comentarios.py    # Creacion y listado de comentarios
└── utils/
    ├── hateoas.py        # Generacion de enlaces HATEOAS
    └── pagination.py     # Logica de paginacion reutilizable
```

### Flujo de Datos

```
Peticion HTTP
    │
    ▼
[Route Handler]  ──  Enrutamiento por dominio (eventos, asistentes, comentarios)
    │
    ▼
[Validacion]  ──  Esquemas Pydantic (Create / Update)
    │
    ▼
[Inyeccion de Dependencias]  ──  get_db() provee la sesion de base de datos
    │
    ▼
[Operaciones ORM]  ──  SQLAlchemy (query, create, update, delete)
    │
    ▼
[Serializacion]  ──  Esquemas Pydantic Response + enlaces HATEOAS
    │
    ▼
[Paginacion]  ──  Envoltorio PaginatedResponse (si es coleccion)
    │
    ▼
Respuesta JSON
```

### Decisiones de Diseno

- **Separacion por capas**: Rutas, modelos, esquemas y utilidades estan desacoplados para facilitar el mantenimiento y la escalabilidad.
- **Inyeccion de dependencias**: La sesion de base de datos se inyecta mediante `Depends(get_db)`, lo que permite un manejo limpio del ciclo de vida de la conexion.
- **Genericos en Pydantic**: `PaginatedResponse[T]` es un modelo generico que envuelve cualquier tipo de recurso paginado, evitando duplicacion de esquemas.
- **HATEOAS Level 3**: Cada recurso incluye enlaces de navegacion (`_links`) que permiten a los clientes descubrir las operaciones disponibles sin depender de documentacion externa.

---

## Modelo de Datos

```
┌─────────────────────┐
│      eventos         │
├─────────────────────┤
│ id        INTEGER PK │
│ nombre    VARCHAR     │
│ fecha     DATETIME    │
│ ubicacion VARCHAR     │
└─────────┬───────────┘
          │ 1:N (CASCADE DELETE)
          │
    ┌─────┴──────┐
    │            │
    ▼            ▼
┌──────────────┐  ┌──────────────┐
│  asistentes  │  │ comentarios  │
├──────────────┤  ├──────────────┤
│ id       PK  │  │ id       PK  │
│ nombre       │  │ texto        │
│ email        │  │ evento_id FK │
│ evento_id FK │  └──────────────┘
└──────────────┘
```

- Las relaciones `1:N` con `CASCADE DELETE` garantizan que al eliminar un evento se borren automaticamente sus asistentes y comentarios.
- Las claves foraneas (`evento_id`) mantienen la integridad referencial.

---

## Endpoints de la API

Todos los endpoints estan versionados bajo el prefijo `/v1/eventos`.

### Eventos

| Metodo | Ruta | Descripcion | Status |
|---|---|---|---|
| `GET` | `/v1/eventos` | Listar eventos (paginado) | `200 OK` |
| `POST` | `/v1/eventos` | Crear un nuevo evento | `201 Created` |
| `GET` | `/v1/eventos/{evento_id}` | Obtener un evento con sus relaciones | `200 OK` |
| `PATCH` | `/v1/eventos/{evento_id}` | Actualizar parcialmente un evento | `200 OK` |
| `DELETE` | `/v1/eventos/{evento_id}` | Eliminar un evento (cascade) | `204 No Content` |

### Asistentes

| Metodo | Ruta | Descripcion | Status |
|---|---|---|---|
| `GET` | `/v1/eventos/{evento_id}/asistentes` | Listar asistentes de un evento (paginado) | `200 OK` |
| `POST` | `/v1/eventos/{evento_id}/asistentes` | Registrar un asistente en un evento | `201 Created` |

### Comentarios

| Metodo | Ruta | Descripcion | Status |
|---|---|---|---|
| `GET` | `/v1/eventos/{evento_id}/comentarios` | Listar comentarios de un evento (paginado) | `200 OK` |
| `POST` | `/v1/eventos/{evento_id}/comentarios` | Crear un comentario en un evento | `201 Created` |

---

## HATEOAS

Cada respuesta incluye un campo `_links` con hipervinculos que describen las acciones disponibles sobre el recurso, siguiendo el principio de **Hypermedia as the Engine of Application State** (Nivel 3 del modelo de madurez de Richardson).

### Ejemplo: Respuesta de un Evento

```json
{
  "id": 1,
  "nombre": "Tech Conference 2025",
  "fecha": "2025-11-04T11:38:05",
  "ubicacion": "Madrid",
  "asistentes": [],
  "comentarios": [],
  "_links": {
    "self": { "href": "/v1/eventos/1" },
    "asistentes": { "href": "/v1/eventos/1/asistentes" },
    "comentarios": { "href": "/v1/eventos/1/comentarios" },
    "update": { "href": "/v1/eventos/1", "method": "PATCH" },
    "delete": { "href": "/v1/eventos/1", "method": "DELETE" }
  }
}
```

### Ejemplo: Respuesta de un Asistente

```json
{
  "id": 1,
  "nombre": "Ana Garcia",
  "email": "ana@email.com",
  "_links": {
    "self": { "href": "/v1/eventos/1/asistentes/1" },
    "evento": { "href": "/v1/eventos/1" },
    "delete": { "href": "/v1/eventos/1/asistentes/1", "method": "DELETE" }
  }
}
```

---

## Paginacion

Los endpoints de coleccion soportan paginacion mediante query params `limit` y `offset`:

```
GET /v1/eventos?limit=10&offset=0
```

### Estructura de Respuesta Paginada

```json
{
  "meta": {
    "total": 50,
    "limit": 10,
    "offset": 0,
    "count": 10
  },
  "data": [ ... ],
  "_links": {
    "self": { "href": "/v1/eventos?limit=10&offset=0" },
    "next": { "href": "/v1/eventos?limit=10&offset=10" }
  }
}
```

| Campo | Descripcion |
|---|---|
| `meta.total` | Total de registros en la coleccion |
| `meta.limit` | Cantidad maxima de elementos por pagina |
| `meta.offset` | Posicion de inicio de la pagina actual |
| `meta.count` | Cantidad de elementos devueltos en esta pagina |
| `_links.self` | Enlace a la pagina actual |
| `_links.next` | Enlace a la siguiente pagina (si existe) |
| `_links.prev` | Enlace a la pagina anterior (si existe) |

---

## Instalacion y Ejecucion

### Requisitos Previos

- Python 3.10 o superior
- pip

### Pasos

```bash
# 1. Clonar el repositorio
git clone https://github.com/CristhianSZ/eventosApi.git
cd eventosApi

# 2. Crear y activar un entorno virtual
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar la API
uvicorn main:app --reload
```

La API estara disponible en `http://localhost:8000`.

### Documentacion Interactiva

FastAPI genera documentacion automatica accesible en:

| Ruta | Descripcion |
|---|---|
| `/docs` | Swagger UI (interfaz interactiva) |
| `/redoc` | ReDoc (documentacion alternativa) |

---

## Ejemplos de Uso

### Crear un evento

```bash
curl -X POST http://localhost:8000/v1/eventos \
  -H "Content-Type: application/json" \
  -d '{
    "nombre": "Hackathon 2025",
    "fecha": "2025-12-15T09:00:00",
    "ubicacion": "Buenos Aires"
  }'
```

### Listar eventos con paginacion

```bash
curl "http://localhost:8000/v1/eventos?limit=5&offset=0"
```

### Registrar un asistente

```bash
curl -X POST http://localhost:8000/v1/eventos/1/asistentes \
  -H "Content-Type: application/json" \
  -d '{
    "nombre": "Carlos Lopez",
    "email": "carlos@email.com"
  }'
```

### Crear un comentario

```bash
curl -X POST http://localhost:8000/v1/eventos/1/comentarios \
  -H "Content-Type: application/json" \
  -d '{
    "texto": "Excelente evento, muy bien organizado."
  }'
```

### Actualizar un evento

```bash
curl -X PATCH http://localhost:8000/v1/eventos/1 \
  -H "Content-Type: application/json" \
  -d '{
    "nombre": "Hackathon 2025 - Edicion Especial"
  }'
```

### Eliminar un evento

```bash
curl -X DELETE http://localhost:8000/v1/eventos/1
```

---

## Nota sobre el Frontend

Este repositorio esta enfocado exclusivamente en el **backend**. La API esta disenada para ser consumida por cualquier cliente frontend (React, Vue, Angular, mobile, etc.) a traves de sus endpoints REST. Gracias a HATEOAS, el frontend puede navegar la API de forma dinamica siguiendo los enlaces provistos en cada respuesta, sin necesidad de hardcodear URLs.
