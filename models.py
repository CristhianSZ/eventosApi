from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from database import Base
import datetime

class Evento(Base):
    __tablename__ = "eventos"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    fecha = Column(DateTime, default=datetime.datetime.utcnow)
    ubicacion = Column(String)
    asistentes = relationship("Asistente", back_populates="evento", cascade="all, delete")
    comentarios = relationship("Comentario", back_populates="evento", cascade="all, delete")

class Asistente(Base):
    __tablename__ = "asistentes"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    email = Column(String, nullable=False)
    evento_id = Column(Integer, ForeignKey("eventos.id"))
    evento = relationship("Evento", back_populates="asistentes")

class Comentario(Base):
    __tablename__ = "comentarios"
    id = Column(Integer, primary_key=True, index=True)
    texto = Column(Text, nullable=False)
    evento_id = Column(Integer, ForeignKey("eventos.id"))
    evento = relationship("Evento", back_populates="comentarios")