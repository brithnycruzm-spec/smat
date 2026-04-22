from sqlalchemy.orm import Session
from sqlalchemy import func
from . import models, schemas

# --- Lógica para Estaciones ---

def crear_estacion(db: Session, estacion: schemas.EstacionCreate):
    nueva_estacion = models.EstacionDB(
        id=estacion.id, 
        nombre=estacion.nombre, 
        ubicacion=estacion.ubicacion
    )
    db.add(nueva_estacion)
    db.commit()
    db.refresh(nueva_estacion)
    return nueva_estacion

def obtener_estaciones(db: Session):
    return db.query(models.EstacionDB).all()

def obtener_estacion_por_id(db: Session, estacion_id: int):
    return db.query(models.EstacionDB).filter(models.EstacionDB.id == estacion_id).first()

# --- Lógica para Lecturas y Estadísticas (Reto Final) ---

def registrar_lectura(db: Session, lectura: schemas.LecturaCreate):
    nueva_lectura = models.LecturaDB(
        valor=lectura.valor, 
        estacion_id=lectura.estacion_id
    )
    db.add(nueva_lectura)
    db.commit()
    db.refresh(nueva_lectura)
    return nueva_lectura

def obtener_reporte_ejecutivo(db: Session):
    # Lógica agregada solicitada en el reto [cite: 63-67]
    total_estaciones = db.query(models.EstacionDB).count()
    total_lecturas = db.query(models.LecturaDB).count()
    
    # Búsqueda del punto crítico máximo [cite: 67, 87]
    valor_maximo = db.query(func.max(models.LecturaDB.valor)).scalar()
    punto_critico = "N/A"
    
    if valor_maximo is not None:
        lectura_tope = db.query(models.LecturaDB).filter(models.LecturaDB.valor == valor_maximo).first()
        if lectura_tope and lectura_tope.estacion:
            punto_critico = lectura_tope.estacion.nombre
            
    return {
        "total_estaciones": total_estaciones,
        "total_lecturas": total_lecturas,
        "punto_critico_maximo": {"estacion": punto_critico, "valor": valor_maximo or 0}
    }