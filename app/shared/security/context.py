from dataclasses import dataclass


@dataclass(frozen=True)
class UserContext:
    user_id: int
    role: str
    store_id: int | None
    modules: frozenset[str]
    permissions: frozenset[str]
    is_principal: bool = False
