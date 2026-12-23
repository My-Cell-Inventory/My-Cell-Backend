from datetime import datetime

from pydantic import BaseModel, Field


class CreateUserRequest(BaseModel):
    nombres: str = Field(min_length=1, max_length=80)
    apellidos: str = Field(min_length=1, max_length=80)
    numero_documento: str = Field(pattern=r"^\d{6,20}$")
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    rol: str
    tipo_dueno: str | None = None
    modulos: list[str] = Field(default_factory=list)
    id_local: int | None = None
    acepta_aviso: bool
    contrasena: str = Field(min_length=8, max_length=15)


class UpdateUserRequest(BaseModel):
    nombres: str = Field(min_length=1, max_length=80)
    apellidos: str = Field(min_length=1, max_length=80)
    numero_documento: str = Field(pattern=r"^\d{6,20}$")
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    id_local: int | None = None
    estado: str


class UpdateStatusRequest(BaseModel):
    activo: bool


class UpdateModulesRequest(BaseModel):
    modulos: list[str]


class ManagedUserResponse(BaseModel):
    id_usuario: int
    nombres: str
    apellidos: str
    numero_documento: str
    email: str
    rol: str
    tipo_dueno: str | None = None
    modulos: list[str]
    id_local: int | None = None
    local_asignado: str | None = None
    estado: str


class ManagedUserListResponse(BaseModel):
    usuarios: list[ManagedUserResponse]


class ManagedUserModulesResponse(BaseModel):
    modulos: list[str]


class CreateUserResponse(BaseModel):
    id_usuario: int


class AuditEntryResponse(BaseModel):
    id: int
    fecha_hora: datetime
    usuario: str
    rol: str
    local: str
    accion: str
    detalle: str
