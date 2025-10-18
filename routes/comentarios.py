from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session
from database import get_db
from models import Evento, Comentario
from schemas import ComentarioCreate, ComentarioResponse, PaginatedResponse
from utils.hateoas import comentario_resource
from utils.pagination import paginate

router = APIRouter()

@router.get("/{evento_id}/comentarios", response_model=PaginatedResponse[ComentarioResponse])
def listar_comentarios(
    evento_id: int,
    request: Request,
    db: Session = Depends(get_db),
    limit: int = Query(10, ge=1),
    offset: int = Query(0, ge=0),
):
    evento = db.query(Evento).get(evento_id)
    if not evento:
        raise HTTPException(status_code=404, detail="Evento no encontrado")
    query = (
        db.query(Comentario)
        .filter(Comentario.evento_id == evento_id)
        .order_by(Comentario.id)
    )
    return paginate(
        query,
        limit=limit,
        offset=offset,
        mapper=comentario_resource,
        request=request,
    )

@router.post(
    "/{evento_id}/comentarios",
    response_model=ComentarioResponse,
    status_code=status.HTTP_201_CREATED,
)
def crear_comentario(evento_id: int, data: ComentarioCreate, db: Session = Depends(get_db)):
    evento = db.query(Evento).get(evento_id)
    if not evento:
        raise HTTPException(status_code=404, detail="Evento no encontrado")
    nuevo = Comentario(**data.dict(), evento_id=evento_id)
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return comentario_resource(nuevo)
