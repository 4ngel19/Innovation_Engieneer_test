# Leads Service — Innovation Engineer (Take-home)

Servicio HTTP que simula la recepción y registro de leads (solicitudes de contacto) provenientes de distintos formularios.

## Stack utilizado

- **Python 3.11+**
- **FastAPI** — framework web para exponer el endpoint, con validación y documentación automática (Swagger/OpenAPI incluidos out-of-the-box).
- **Pydantic v2** — define y valida el esquema del lead (incluyendo formato de email vía `EmailStr`).
- **Uvicorn** — servidor ASGI para correr la app.
- **pytest** + **FastAPI TestClient** (basado en `httpx`) — tests automatizados del endpoint.
- Sin base de datos externa: los leads se guardan **en memoria** (lista en el proceso).

## Instrucciones para ejecutar en local

Requisitos: Python 3.11 o superior.

```bash
# 1. Crear entorno virtual (recomendado)
python3 -m venv venv
source venv/bin/activate   # En Windows: venv\Scripts\activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Levantar el servidor
uvicorn main:app --reload
```

El servidor arranca en `http://localhost:8000`.

No requiere variables de entorno. FastAPI expone además documentación interactiva automática en:
- `http://localhost:8000/docs` (Swagger UI)
- `http://localhost:8000/redoc` (ReDoc)

## Endpoints

### `POST /leads`
Recibe un lead y lo registra.

**Body (JSON):**
```json
{
  "name": "Juan Perez",
  "email": "juan@example.com",
  "company": "ACME",
  "message": "Quiero más información"
}
```
- `name` (string, **requerido**, no puede ser vacío)
- `email` (string, **requerido**, validado como email con Pydantic `EmailStr`)
- `company` (string, opcional)
- `message` (string, opcional)

**Respuesta exitosa (201):**
```json
{
  "status": "ok",
  "id": "a1b2c3d4-...",
  "receivedAt": "2026-08-14T14:29:53.344000Z"
}
```

**Respuesta de error (400):**
```json
{ "error": "Email inválido" }
```

### `GET /leads`
Devuelve el listado de leads registrados en memoria (útil para verificar el registro).

### `GET /health`
Chequeo simple de que el servicio está vivo.
```json
{ "status": "ok", "uptime": 12.34 }
```

## Ejemplos de prueba (curl)

```bash
# Lead válido
curl -X POST http://localhost:8000/leads \
  -H "Content-Type: application/json" \
  -d '{"name":"Juan Perez","email":"juan@example.com","company":"ACME","message":"Quiero info"}'

# Falta email (error 400)
curl -X POST http://localhost:8000/leads \
  -H "Content-Type: application/json" \
  -d '{"name":"Juan Perez"}'

# Email con formato inválido (error 400)
curl -X POST http://localhost:8000/leads \
  -H "Content-Type: application/json" \
  -d '{"name":"Juan Perez","email":"no-es-un-email"}'

# Ver listado de leads registrados
curl http://localhost:8000/leads

# Health check
curl http://localhost:8000/health
```

También se puede probar desde `http://localhost:8000/docs` (Swagger UI interactivo) o importando la URL en Postman.

## Tests

```bash
pytest -v
```

Incluye 9 tests que cubren: health check, creación exitosa (con y sin campos opcionales), validaciones fallidas (name faltante, email faltante, email con formato inválido, name vacío), y verificación de que los leads quedan registrados correctamente con IDs únicos.

## Despliegue

Este servicio puede desplegarse fácilmente en Render, Railway o Fly.io:

1. Subir el repositorio a GitHub.
2. En Render → "New Web Service" → conectar el repo.
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. No requiere variables de entorno adicionales.

*(Si se despliega, agregar aquí la URL pública, por ejemplo: `https://leads-service.onrender.com/leads`)*

## Decisiones de diseño

**Por qué elegí este stack:** FastAPI combinado con Pydantic permite declarar el esquema del lead una sola vez y obtener automáticamente validación, serialización y documentación (Swagger). Esto reduce el código boilerplate de validación manual y hace explícitas las reglas del dominio (campos requeridos, tipo email) directamente en el modelo, en vez de esparcirlas en el handler del endpoint. Para un ejercicio de alcance acotado, es un stack que da mucho valor con poco código.

**Cómo manejo errores:** La validación ocurre en dos capas. Primero, Pydantic valida el esquema básico (tipos, campo `email` con formato válido vía `EmailStr`) y dispara un `RequestValidationError` si algo falla; interceptamos esa excepción con un `exception_handler` propio para devolver `400` (en vez del `422` por defecto de FastAPI) junto con un JSON `{"error": "..."}` con un mensaje claro y específico. Segundo, agrego un `field_validator` custom en el modelo `LeadCreate` para rechazar un `name` compuesto solo de espacios en blanco, algo que la validación de tipo por sí sola no detecta. Este enfoque en capas mantiene la lógica de validación centralizada en el modelo, no en el endpoint.

**Qué simplificaciones hice por tiempo:** El almacenamiento es en memoria (una lista dentro del proceso), por lo que los datos se pierden al reiniciar el servidor; no se justifica levantar una base de datos para este ejercicio. No agregué autenticación ni rate limiting, ya que no estaban dentro del alcance mínimo. El endpoint `GET /leads` no era obligatorio, pero lo agregué como forma simple de comprobar visualmente que el registro en memoria funciona, complementando el log estructurado que se emite en consola por cada lead recibido.
