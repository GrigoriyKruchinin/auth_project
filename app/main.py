import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.db.database import init_db, close_db
from app.api.v1 import auth, users, roles, mock, admin_panel


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    logger.info("Приложение запущено")
    yield
    await close_db()
    logger.info("Приложение завершило работу")


app = FastAPI(title="Auth System", lifespan=lifespan)


app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/api/v1/users", tags=["User Profile"])
app.include_router(roles.router, prefix="/api/v1/roles", tags=["Roles & Permissions"])
app.include_router(mock.router, prefix="/api/v1/mock", tags=["Mock Objects"])
app.include_router(
    admin_panel.router, prefix="/api/v1/admin-panel", tags=["Admin Panel (Demo)"]
)
