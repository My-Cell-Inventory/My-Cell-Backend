from datetime import datetime

from pydantic import BaseModel


class UserSummary(BaseModel):
    user_id: int
    nombre: str
    correo: str
    rol: str
    is_principal: bool


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_at: datetime
    usuario: UserSummary
    modulos: list[str]
