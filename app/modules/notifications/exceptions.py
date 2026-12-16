class NotificationNotFound(Exception):
    def __init__(self, notification_id: int) -> None:
        super().__init__(f"Notificación {notification_id} no encontrada para el usuario.")
