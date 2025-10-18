from datetime import datetime
from typing import Dict, Generic, List, Optional, TypeVar

from pydantic import BaseModel, EmailStr, Field, ConfigDict
from pydantic.generics import GenericModel


class PaginationMeta(BaseModel):
    total: int
    limit: int
    offset: int
    count: int


class Link(BaseModel):
    href: str
    method: Optional[str] = None


T = TypeVar("T")


class PaginatedResponse(GenericModel, Generic[T]):
    meta: PaginationMeta
    data: List[T]
    links: Dict[str, Link] = Field(default_factory=dict, alias="_links")

    model_config = ConfigDict(populate_by_name=True)


class ComentarioBase(BaseModel):
    texto: str

class ComentarioCreate(ComentarioBase):
    pass

class ComentarioResponse(ComentarioBase):
    id: int
    links: Dict[str, Link] = Field(default_factory=dict, alias="_links")
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

class AsistenteBase(BaseModel):
    nombre: str
    email: EmailStr

class AsistenteCreate(AsistenteBase):
    pass

class AsistenteResponse(AsistenteBase):
    id: int
    links: Dict[str, Link] = Field(default_factory=dict, alias="_links")
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

class EventoBase(BaseModel):
    nombre: str
    fecha: Optional[datetime] = None
    ubicacion: Optional[str] = None

class EventoCreate(EventoBase):
    pass

class EventoUpdate(BaseModel):
    nombre: Optional[str]
    fecha: Optional[datetime]

class EventoResponse(EventoBase):
    id: int
    asistentes: List[AsistenteResponse] = Field(default_factory=list)
    comentarios: List[ComentarioResponse] = Field(default_factory=list)
    links: Dict[str, Link] = Field(default_factory=dict, alias="_links")
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
