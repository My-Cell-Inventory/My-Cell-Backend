from typing import cast

from passlib.context import CryptContext  # type: ignore[import-untyped]

_password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return cast(str, _password_context.hash(password))


def verify_password(password: str, password_hash: str) -> bool:
    return cast(bool, _password_context.verify(password, password_hash))
