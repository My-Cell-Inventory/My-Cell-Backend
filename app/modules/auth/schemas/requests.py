from pydantic import BaseModel, Field, SecretStr


class LoginRequest(BaseModel):
    numero_documento: str = Field(min_length=6, max_length=20)
    contrasena: SecretStr = Field(min_length=8)
