from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session
from database import get_db
from models import Evento, Asistente
from schemas import AsistenteCreate, AsistenteResponse, PaginatedResponse
from utils.hateoas import asistente_resource
from utils.pagination import paginate

router = APIRouter()

@router.get("/{evento_id}/asistentes", response_model=PaginatedResponse[AsistenteResponse])
def listar_asistentes(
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
        db.query(Asistente)
        .filter(Asistente.evento_id == evento_id)
        .order_by(Asistente.nombre)
    )
    return paginate(
        query,
        limit=limit,
        offset=offset,
        mapper=asistente_resource,
        request=request,
    )

@router.post(
    "/{evento_id}/asistentes",
    response_model=AsistenteResponse,
    status_code=status.HTTP_201_CREATED,
)
def registrar_asistente(evento_id: int, data: AsistenteCreate, db: Session = Depends(get_db)):
    evento = db.query(Evento).get(evento_id)
    if not evento:
        raise HTTPException(status_code=404, detail="Evento no encontrado")
    nuevo = Asistente(**data.dict(), evento_id=evento_id)
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return asistente_resource(nuevo)
