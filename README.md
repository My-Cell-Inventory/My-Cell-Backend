# MY-Cell-Backend

## Requisitos

- Python 3.12
- Docker Desktop con Docker Compose
- Repositorios `My-Cell-Backend` y `My-Cell-DB` en la misma carpeta

## Iniciar PostgreSQL y aplicar el esquema

Desde PowerShell, abre la carpeta `My-Cell-DB`:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
docker compose -p my-cell-db up -d --wait postgres
docker compose -p my-cell-db --profile tooling run --rm --build liquibase validate
docker compose -p my-cell-db --profile tooling run --rm liquibase update
```

## Ejecutar la API localmente

Desde la carpeta `My-Cell-Backend`:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

El comando local utiliza `DATABASE_URL` con `localhost`. En Docker Compose, `MYCELL_DOCKER_DATABASE_URL` debe apuntar a `host.docker.internal` para conectarse al PostgreSQL publicado por `My-Cell-DB`.

## Ejecutar la API con Docker

Con PostgreSQL iniciado según los pasos anteriores y estando en la raíz de `My-Cell-Backend`:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
docker compose up --build -d
docker compose logs -f backend
```

Para detener la API:

```powershell
docker compose down
```

## Comprobar la API

- Salud del proceso: `http://localhost:8000/health`
- Conexión a PostgreSQL: `http://localhost:8000/ready`
- OpenAPI: `http://localhost:8000/docs`

## Configuración de correo SMTP

El backend usa Gmail por SMTP con STARTTLS. Define estas variables en `.env`:

```dotenv
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
MAIL_USERNAME=correo_del_sistema@gmail.com
MAIL_APP_PASSWORD=contraseña_de_aplicación
```

`MAIL_APP_PASSWORD` debe ser la contraseña de aplicación de 16 caracteres de
Google, sin espacios. No publiques `.env` ni subas credenciales a Git.
