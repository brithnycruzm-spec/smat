import pytest
from fastapi.testclient import TestClient
from app.main import app  # Importante: usar 'app.main'
from app.database import Base, engine, SessionLocal

# Configuración del cliente de pruebas
client = TestClient(app)
#nuevo
@pytest.fixture(scope="module")
def setup_db():
    # Crea las tablas antes de las pruebas
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    yield db
    # Limpia la base de datos después de las pruebas
    Base.metadata.drop_all(bind=engine)
    db.close()

def test_dashboard_auditoria_calculos(setup_db):
    """
    TDD: Valida que el resumen ejecutivo calcule correctamente:
    1. Total de estaciones.
    2. Total de lecturas.
    3. Estación con el valor máximo (Punto crítico).
    """
    # 1. Insertamos datos de prueba controlados
    # Estación A (ID 1) con una lectura de 15.0
    client.post("/estaciones/", json={"id": 1, "nombre": "Estación Rímac", "ubicacion": "Lima"})
    client.post("/lecturas/", json={"estacion_id": 1, "valor": 15.0})

    # Estación B (ID 2) con una lectura de 85.5 (Punto Crítico Máximo)
    client.post("/estaciones/", json={"id": 2, "nombre": "Estación Chillón", "ubicacion": "Lima"})
    client.post("/lecturas/", json={"estacion_id": 2, "valor": 85.5})

    # 2. Ejecutamos la petición al endpoint de estadísticas
    response = client.get("/estaciones/stats")
    data = response.json()

    # 3. Validaciones Aritméticas (Asersiones) 
    assert response.status_code == 200
    assert data["total_estaciones"] == 2  # Deben haber 2 estaciones registradas
    assert data["total_lecturas"] == 2     # Deben haber 2 lecturas procesadas
    
    # Verificamos que identifique correctamente el punto crítico máximo
    assert data["punto_critico_maximo"]["estacion"] == "Estación Chillón"
    assert data["punto_critico_maximo"]["valor"] == 85.5
