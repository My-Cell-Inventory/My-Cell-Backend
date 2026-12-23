class NotificationNotFound(Exception):
    def __init__(self, notification_id: int) -> None:
        super().__init__(f"Notificación {notification_id} no encontrada para el usuario.")


class EmailDeliveryError(Exception):
    def __init__(self, message: str = "No fue posible enviar el correo") -> None:
        super().__init__(message)
