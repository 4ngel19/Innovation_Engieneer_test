import logging
import time
import uuid

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.models import Lead, LeadCreate, LeadResponse

logger = logging.getLogger("leads_service")
logging.basicConfig(level=logging.INFO)

app = FastAPI(title="Leads Service", version="1.0.0")

# "Base de datos" en memoria
leads_db: list[Lead] = []
start_time = time.time()


@app.get("/health")
def health():
    """Chequeo simple de que el servicio está vivo."""
    return {"status": "ok", "uptime": round(time.time() - start_time, 2)}


@app.post("/leads", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
def create_lead(payload: LeadCreate):
    """Recibe un lead, lo valida (vía Pydantic) y lo registra en memoria."""
    lead = Lead(id=str(uuid.uuid4()), **payload.model_dump())
    leads_db.append(lead)

    # Log estructurado del lead registrado
    logger.info("lead_received", extra={"lead": lead.model_dump(mode="json")})

    return LeadResponse(status="ok", id=lead.id, receivedAt=lead.received_at)


@app.get("/leads")
def list_leads():
    """Devuelve el listado de leads registrados en memoria."""
    return {"count": len(leads_db), "leads": leads_db}


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Traduce los errores de validación de Pydantic/FastAPI a un JSON
    simple y claro, con código 400 (en vez del 422 por defecto de FastAPI).
    """
    errors = exc.errors()
    if errors:
        first = errors[0]
        field = first["loc"][-1] if first.get("loc") else "body"
        msg = first.get("msg", "Datos inválidos")

        # Mensajes más amigables para los casos pedidos en el requerimiento
        if field == "email":
            error_msg = "Email inválido"
        elif field == "name":
            error_msg = 'El campo "name" es obligatorio'
        else:
            error_msg = f"{field}: {msg}"
    else:
        error_msg = "Datos inválidos"

    return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"error": error_msg})
