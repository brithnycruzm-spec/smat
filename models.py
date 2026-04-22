#Definicion de Tablas SQL
from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class EstacionDB(Base):
    __tablename__ = "estaciones"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String)
    ubicacion = Column(String)

    #Relacion: permite acceder a las lecturas desde el objeto estacion
    lecturas = relationship("LecturaDB", back_populates="estacion")

class LecturaDB(Base):
    _tablename_="lecturas"

    id = Column(Integer, primary_key=True, index=True)
    valor = Column(Float)
    estacion_id = Column(Integer, ForeignKey("estaciones.id"))

    estacion = relationship("EstacionDB", back_populates="lecturas")
    