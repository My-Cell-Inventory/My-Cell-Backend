from typing import Annotated

from pydantic import BaseModel, Field, SecretStr, StrictStr, StringConstraints

DocumentNumber = Annotated[
    StrictStr,
    StringConstraints(strip_whitespace=True, pattern=r"^\d{6,20}$"),
]


class LoginRequest(BaseModel):
    numero_documento: DocumentNumber
    contrasena: SecretStr = Field(min_length=8, max_length=128)
