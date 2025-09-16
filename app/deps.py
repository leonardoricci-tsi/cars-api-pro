import os
from fastapi import HTTPException, Security, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

ADMIN = os.getenv("ADMIN_TOKEN", "admin-token")
READER = os.getenv("READER_TOKEN", "read-token")

# Botão authorize
bearer_scheme = HTTPBearer(auto_error=False)

def get_role(credentials: HTTPAuthorizationCredentials | None = Security(bearer_scheme)):
    # Sem header Authorization -> usuário anônimo
    if not credentials:
        return "anon"

    token = credentials.credentials
    if token == ADMIN:
        return "admin"
    if token == READER:
        return "reader"

    # Token enviado mas inválido
    raise HTTPException(401, "Token inválido")

def require_admin(role: str = Depends(get_role)):
    if role != "admin":
        raise HTTPException(403, "Acesso restrito a administradores")
