from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


class LeadCreate(BaseModel):
    """Datos que llegan en el body del POST /leads."""

    name: str = Field(..., description="Nombre del lead")
    email: EmailStr = Field(..., description="Email del lead")
    company: Optional[str] = Field(default=None, description="Empresa (opcional)")
    message: Optional[str] = Field(default=None, description="Mensaje (opcional)")

    @field_validator("name")
    @classmethod
    def name_no_vacio(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError('El campo "name" es obligatorio')
        return v.strip()

    @field_validator("company", "message")
    @classmethod
    def strip_opcionales(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        v = v.strip()
        return v or None


class Lead(LeadCreate):
    """Lead ya registrado, con datos generados por el servidor."""

    id: str
    received_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class LeadResponse(BaseModel):
    """Respuesta de confirmación tras registrar un lead."""

    status: str = "ok"
    id: str
    receivedAt: datetime
