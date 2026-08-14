from fastapi.testclient import TestClient

from main import app, leads_db

client = TestClient(app)


def setup_function():
    """Limpia el registro en memoria antes de cada test."""
    leads_db.clear()


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_lead_valido():
    payload = {
        "name": "Juan Perez",
        "email": "juan@example.com",
        "company": "ACME",
        "message": "Quiero info",
    }
    response = client.post("/leads", json=payload)
    body = response.json()

    assert response.status_code == 201
    assert body["status"] == "ok"
    assert "id" in body
    assert "receivedAt" in body


def test_create_lead_sin_company_ni_message():
    payload = {"name": "Ana", "email": "ana@example.com"}
    response = client.post("/leads", json=payload)
    assert response.status_code == 201


def test_create_lead_sin_name_falla():
    payload = {"email": "juan@example.com"}
    response = client.post("/leads", json=payload)
    assert response.status_code == 400
    assert "error" in response.json()


def test_create_lead_sin_email_falla():
    payload = {"name": "Juan Perez"}
    response = client.post("/leads", json=payload)
    assert response.status_code == 400
    assert "error" in response.json()


def test_create_lead_email_invalido_falla():
    payload = {"name": "Juan Perez", "email": "no-es-un-email"}
    response = client.post("/leads", json=payload)
    assert response.status_code == 400
    assert response.json()["error"] == "Email inválido"


def test_create_lead_name_vacio_falla():
    payload = {"name": "   ", "email": "juan@example.com"}
    response = client.post("/leads", json=payload)
    assert response.status_code == 400


def test_lead_queda_registrado_en_listado():
    client.post("/leads", json={"name": "Juan", "email": "juan@example.com"})
    client.post("/leads", json={"name": "Ana", "email": "ana@example.com"})

    response = client.get("/leads")
    body = response.json()

    assert response.status_code == 200
    assert body["count"] == 2
    assert len(body["leads"]) == 2


def test_ids_son_unicos():
    r1 = client.post("/leads", json={"name": "Juan", "email": "juan@example.com"})
    r2 = client.post("/leads", json={"name": "Ana", "email": "ana@example.com"})
    assert r1.json()["id"] != r2.json()["id"]
