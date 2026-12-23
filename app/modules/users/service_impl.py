from app.modules.audit.service.audit_service import AuditService
from app.modules.auth.models.identity import Role, User, UserRole
from app.modules.notifications.service.email_service import EmailService
from app.modules.stores.models.stores import Store
from app.modules.users.repository import UserManagementRepository
from app.modules.users.schemas import CreateUserRequest, ManagedUserResponse
from app.shared.security.passwords import hash_password
from app.shared.unit_of_work import SqlAlchemyUnitOfWork


class UserManagementServiceImpl:
    def __init__(
        self,
        users: UserManagementRepository,
        audit: AuditService,
        email: EmailService,
        unit_of_work: SqlAlchemyUnitOfWork,
    ) -> None:
        self.users = users
        self.audit = audit
        self.email = email
        self.unit_of_work = unit_of_work

    async def create(self, body: CreateUserRequest, granted_by: int) -> int:
        if not body.acepta_aviso:
            raise ValueError("Se requiere aceptación del aviso")
        if body.rol == "encargado":
            if body.id_local is None:
                raise ValueError("Se requiere local")
            role_name = "manager"
            is_principal = False
            module_codes: list[str] = []
        elif body.rol == "dueno" and body.tipo_dueno == "secundario":
            role_name = "owner"
            is_principal = False
            module_codes = body.modulos
        else:
            raise ValueError("Rol inválido")

        async with self.unit_of_work.transaction():
            user_id = await self.users.create(
                document_number=body.numero_documento,
                first_names=body.nombres,
                last_names=body.apellidos,
                email=str(body.email),
                password_hash=hash_password(body.contrasena),
                role_name=role_name,
                is_principal=is_principal,
                store_id=body.id_local,
                module_codes=module_codes,
                granted_by=granted_by,
            )
            await self.audit.register(
                granted_by,
                body.id_local,
                "identity.user_created",
                f"Usuario creado: id {user_id}, documento {body.numero_documento}",
            )
        await self.email.send(
            str(body.email),
            "Cuenta creada en My Cell | Inventario",
            (
                f"Hola {body.nombres} {body.apellidos},\n\n"
                "Tu cuenta fue creada en My Cell | Inventario.\n"
                "Usa tu número de documento y la contraseña temporal "
                "proporcionada por el administrador para ingresar."
            ),
        )
        return user_id

    async def list_users(self) -> list[ManagedUserResponse]:
        rows = await self.users.list_users()
        return [
            self._map_user(user, role, user_role, store)
            for user, role, user_role, store in rows
        ]

    def _map_user(
        self,
        user: User,
        role: Role,
        user_role: UserRole,
        store: Store | None,
    ) -> ManagedUserResponse:
        return ManagedUserResponse(
            id_usuario=user.user_id,
            nombres=user.first_names,
            apellidos=user.last_names,
            numero_documento=user.document_number,
            email=user.email,
            rol="encargado" if role.name == "manager" else "dueno",
            tipo_dueno="principal" if user_role.is_principal else "secundario",
            modulos=[],
            id_local=store.store_id if store else None,
            local_asignado=store.name if store else None,
            estado="activo" if user.is_active else "inactivo",
        )
