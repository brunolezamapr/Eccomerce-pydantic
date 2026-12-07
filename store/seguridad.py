
from fastapi import Security,HTTPException,status
from fastapi.security import APIKeyHeader

api_key_header = APIKeyHeader(name="X-API-KEY",auto_error=False)
API_KEY_SECRETA = "sk-tienda-2026"


def verificar_api_key(api_key:str | None  = Security(api_key_header)):
    if api_key != API_KEY_SECRETA:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="API Key inválida o faltante")

    return api_key



