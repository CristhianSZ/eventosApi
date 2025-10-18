from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session
from database import get_db, engine
from models import Base, Evento
from schemas import EventoCreate, EventoResponse, EventoUpdate, PaginatedResponse
from utils.hateoas import evento_resource
from utils.pagination import paginate

Base.metadata.create_all(bind=engine)

router = APIRouter()

@router.get("/", response_model=PaginatedResponse[EventoResponse])
def listar_eventos(
    request: Request,
    db: Session = Depends(get_db),
    limit: int = Query(10, ge=1),
    offset: int = Query(0, ge=0),
):
    query = db.query(Evento).order_by(Evento.id)
    return paginate(
        query,
        limit=limit,
        offset=offset,
        mapper=evento_resource,
        request=request,
    )

@router.post("/", response_model=EventoResponse, status_code=status.HTTP_201_CREATED)
def crear_evento(evento: EventoCreate, db: Session = Depends(get_db)):
    if not evento.fecha:
        raise HTTPException(status_code=400, detail="El campo 'fecha' es obligatorio")
    nuevo = Evento(**evento.dict())
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return evento_resource(nuevo, include_related=True)

@router.get("/{evento_id}", response_model=EventoResponse)
def obtener_evento(evento_id: int, db: Session = Depends(get_db)):
    evento = db.query(Evento).get(evento_id)
    if not evento:
        raise HTTPException(status_code=404, detail="Evento no encontrado")
    return evento_resource(evento, include_related=True)

@router.patch("/{evento_id}", response_model=EventoResponse)
def actualizar_evento(evento_id: int, data: EventoUpdate, db: Session = Depends(get_db)):
    evento = db.query(Evento).get(evento_id)
    if not evento:
        raise HTTPException(status_code=404, detail="Evento no encontrado")
    for key, value in data.dict(exclude_unset=True).items():
        setattr(evento, key, value)
    db.commit()
    db.refresh(evento)
    return evento_resource(evento, include_related=True)

@router.delete("/{evento_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_evento(evento_id: int, db: Session = Depends(get_db)):
    evento = db.query(Evento).get(evento_id)
    if not evento:
        raise HTTPException(status_code=404, detail="Evento no encontrado")
    db.delete(evento)
    db.commit()
