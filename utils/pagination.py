from typing import Callable, Dict, TypeVar

from fastapi import Request
from sqlalchemy.orm import Query

from schemas import Link, PaginatedResponse, PaginationMeta

T = TypeVar("T")
ModelT = TypeVar("ModelT")


def paginate(
    query: Query,
    *,
    limit: int,
    offset: int,
    mapper: Callable[[ModelT], T],
    request: Request,
) -> PaginatedResponse[T]:
    # Calcula el total de registros ignorando ordenamientos añadidos a la consulta.
    total = query.order_by(None).count()
    # Recupera la página solicitada y transforma cada modelo con el mapper recibido.
    items = query.limit(limit).offset(offset).all()
    data = [mapper(item) for item in items]

    # Construye la metadata con información de paginación para el cliente.
    meta = PaginationMeta(
        total=total,
        limit=limit,
        offset=offset,
        count=len(data),
    )

    links: Dict[str, Link] = {
        "self": Link(href=str(request.url.include_query_params(limit=limit, offset=offset)))
    }

    next_offset = offset + limit
    if next_offset < total:
        links["next"] = Link(
            href=str(request.url.include_query_params(limit=limit, offset=next_offset))
        )

    # Si hay elementos anteriores, expone enlace a la página previa.
    if offset > 0:
        prev_offset = max(offset - limit, 0)
        links["prev"] = Link(
            href=str(request.url.include_query_params(limit=limit, offset=prev_offset))
        )

    return PaginatedResponse(meta=meta, data=data, links=links)
