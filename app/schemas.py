from pydantic import BaseModel
from typing import List, Optional

class LecturaCreate(BaseModel):
    estacion_id: int
    valor: float

class EstacionCreate(BaseModel):
    id: int
    nombre: str
    ubicacion: str