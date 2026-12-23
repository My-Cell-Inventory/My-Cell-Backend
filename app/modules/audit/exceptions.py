class AuditError(Exception):
    """Base audit-domain error."""


class AuditActionNotFound(AuditError):
    def __init__(self, action_code: str) -> None:
        super().__init__(f"Tipo de acción no configurado: {action_code}")
