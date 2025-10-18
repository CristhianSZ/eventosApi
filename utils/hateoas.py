from typing import Iterable, List

from models import Evento, Asistente, Comentario
from schemas import (
    AsistenteResponse,
    ComentarioResponse,
    EventoResponse,
)


def evento_links(evento_id: int) -> dict:
    base = f"/v1/eventos/{evento_id}"
    return {
        "self": {"href": base},
        "asistentes": {"href": f"{base}/asistentes"},
        "comentarios": {"href": f"{base}/comentarios"},
        "update": {"href": base, "method": "PATCH"},
        "delete": {"href": base, "method": "DELETE"},
    }


def asistente_links(evento_id: int, asistente_id: int) -> dict:
    base = f"/v1/eventos/{evento_id}/asistentes/{asistente_id}"
    return {
        "self": {"href": base},
        "evento": {"href": f"/v1/eventos/{evento_id}"},
        "delete": {"href": base, "method": "DELETE"},
    }


def comentario_links(evento_id: int, comentario_id: int) -> dict:
    base = f"/v1/eventos/{evento_id}/comentarios/{comentario_id}"
    return {
        "self": {"href": base},
        "evento": {"href": f"/v1/eventos/{evento_id}"},
        "delete": {"href": base, "method": "DELETE"},
    }


def _map_asistentes(items: Iterable[Asistente]) -> List[AsistenteResponse]:
    resources: List[AsistenteResponse] = []
    for asistente in items:
        resource = AsistenteResponse.from_orm(asistente)
        resource.links = asistente_links(asistente.evento_id, asistente.id)
        resources.append(resource)
    return resources


def _map_comentarios(items: Iterable[Comentario]) -> List[ComentarioResponse]:
    resources: List[ComentarioResponse] = []
    for comentario in items:
        resource = ComentarioResponse.from_orm(comentario)
        resource.links = comentario_links(comentario.evento_id, comentario.id)
        resources.append(resource)
    return resources


def evento_resource(evento: Evento, include_related: bool = False) -> EventoResponse:
    resource = EventoResponse.from_orm(evento)
    resource.links = evento_links(evento.id)
    resource.asistentes = []
    resource.comentarios = []
    if include_related:
        resource.asistentes = _map_asistentes(getattr(evento, "asistentes", []))
        resource.comentarios = _map_comentarios(getattr(evento, "comentarios", []))
    return resource


def asistente_resource(asistente: Asistente) -> AsistenteResponse:
    resource = AsistenteResponse.from_orm(asistente)
    resource.links = asistente_links(asistente.evento_id, asistente.id)
    return resource


def comentario_resource(comentario: Comentario) -> ComentarioResponse:
    resource = ComentarioResponse.from_orm(comentario)
    resource.links = comentario_links(comentario.evento_id, comentario.id)
    return resource
