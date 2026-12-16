class AuthError(Exception):
    """Base authentication-domain error."""


class InvalidCredentials(AuthError):
    def __init__(self) -> None:
        super().__init__("Documento o contraseña incorrectos")
