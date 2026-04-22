from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from . import models, schemas, database, crud

# 1. Inicialización de la Base de Datos
# Crea las tablas en smat.db al iniciar la aplicación [cite: 31, 36]
models.Base.metadata.create_all(bind=database.engine)

# 2. Configuración de Metadatos Globales (Lab 4.2) [cite: 83-85]
app = FastAPI(
    title="SMAT - Sistema de Monitoreo de Alerta Temprana",
    description="""
API robusta para la gestión y monitoreo de desastres naturales.
Permite la telemetría de sensores en tiempo real y el cálculo de niveles de riesgo.

**Entidades principales:**
* **Estaciones:** Puntos de monitoreo físico.
* **Lecturas:** Datos capturados por sensores.
* **Riesgos:** Análisis de criticidad basado en umbrales.
""",
    version="1.0.0",
    contact={
        "name": "Soporte Técnico SMAT - FISI",
        "url": "http://fisi.unmsm.edu.pe",
        "email": "desarrollo.smat@unmsm.edu.pe",
    }
)

# 3. Configuración de Seguridad CORS (Lab 4.3) [cite: 41, 49-55]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- ENDPOINTS (Utilizando la lógica de crud.py) ---

@app.get("/estaciones/stats", tags=["Reportes Históricos"], summary="Resumen ejecutivo del sistema")
def obtener_stats(db: Session = Depends(database.get_db)):
    # Llama a la lógica avanzada del Reto Final en crud.py [cite: 58, 63-67]
    return crud.obtener_reporte_ejecutivo(db)

@app.post("/estaciones/", status_code=201, tags=["Gestión de Infraestructura"])
def crear_estacion(estacion: schemas.EstacionCreate, db: Session = Depends(database.get_db)):
    return crud.crear_estacion(db=db, estacion=estacion)

@app.get("/estaciones/", tags=["Gestión de Infraestructura"])
def listar_estaciones(db: Session = Depends(database.get_db)):
    return crud.obtener_estaciones(db)

@app.post("/lecturas/", status_code=201, tags=["Telemetría de Sensores"])
def registrar_lectura(lectura: schemas.LecturaCreate, db: Session = Depends(database.get_db)):
    # Primero verificamos si la estación existe usando crud [cite: 92]
    db_estacion = crud.obtener_estacion_por_id(db, estacion_id=lectura.estacion_id)
    if not db_estacion:
        raise HTTPException(status_code=404, detail="Estación no existe")
    return crud.registrar_lectura(db=db, lectura=lectura)

@app.get("/estaciones/{id}/riesgo", tags=["Análisis de Riesgo"])
def calcular_riesgo(id: int, db: Session = Depends(database.get_db)):
    # Esta lógica de cálculo puede quedarse aquí o ir a crud.py
    estacion = crud.obtener_estacion_por_id(db, id)
    if not estacion:
        raise HTTPException(status_code=404, detail="Estación no encontrada")
    
    if not estacion.lecturas:
        return {"id": id, "nivel": "SIN DATOS", "valor": 0}
    
    ultima_valor = estacion.lecturas[-1].valor
    nivel = "PELIGRO" if ultima_valor > 20.0 else "ALERTA" if ultima_valor > 10.0 else "NORMAL"
    return {"id": id, "valor": ultima_valor, "nivel": nivel}