from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    SmallInteger,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.models import Base


class User(Base):
    __tablename__ = "users"
    __table_args__ = {"schema": "identity"}

    user_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    document_number: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    first_names: Mapped[str] = mapped_column(String(80), nullable=False)
    last_names: Mapped[str] = mapped_column(String(80), nullable=False)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    store_id: Mapped[int | None] = mapped_column(ForeignKey("stores.stores.store_id"))
    manager_store_id: Mapped[int | None] = mapped_column(
        ForeignKey("stores.stores.store_id"), nullable=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Session(Base):
    __tablename__ = "sessions"
    __table_args__ = {"schema": "identity"}

    session_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("identity.users.user_id"), nullable=False)
    last_activity_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    close_reason: Mapped[str | None] = mapped_column(String(20))
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Role(Base):
    __tablename__ = "roles"
    __table_args__ = {"schema": "identity"}

    role_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class UserRole(Base):
    __tablename__ = "user_roles"
    __table_args__ = {"schema": "identity"}

    user_id: Mapped[int] = mapped_column(ForeignKey("identity.users.user_id"), primary_key=True)
    role_id: Mapped[int] = mapped_column(ForeignKey("identity.roles.role_id"), nullable=False)
    is_principal: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Module(Base):
    __tablename__ = "modules"
    __table_args__ = {"schema": "identity"}

    module_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    code: Mapped[str] = mapped_column(String(5), unique=True, nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Permission(Base):
    __tablename__ = "permissions"
    __table_args__ = {"schema": "identity"}

    permission_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    code: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    module_id: Mapped[int] = mapped_column(ForeignKey("identity.modules.module_id"), nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class RolePermission(Base):
    __tablename__ = "role_permissions"
    __table_args__ = {"schema": "identity"}

    role_id: Mapped[int] = mapped_column(ForeignKey("identity.roles.role_id"), primary_key=True)
    permission_id: Mapped[int] = mapped_column(
        ForeignKey("identity.permissions.permission_id"), primary_key=True
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class UserModule(Base):
    __tablename__ = "user_modules"
    __table_args__ = {"schema": "identity"}

    user_id: Mapped[int] = mapped_column(ForeignKey("identity.users.user_id"), primary_key=True)
    module_id: Mapped[int] = mapped_column(
        ForeignKey("identity.modules.module_id"), primary_key=True
    )
    granted_by: Mapped[int] = mapped_column(ForeignKey("identity.users.user_id"), nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
