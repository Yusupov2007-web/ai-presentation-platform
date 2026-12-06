from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.core.config import get_settings
from src.core.redis import close_redis
from src.modules.auth.router import router as auth_router
from src.modules.users.router import router as users_router
from src.modules.templates.router import router as templates_router
from src.modules.presentations.router import router as presentations_router
from src.modules.wallet.router import router as wallet_router
from src.modules.payments.router import router as payments_router
from src.modules.referrals.router import router as referrals_router
from src.modules.academic.router import router as academic_router
from src.modules.assistant.router import router as assistant_router
from src.modules.documents.router import router as documents_router
from src.modules.admin.router import router as admin_router
from src.modules.bot_webhook.router import (
    close_bot_session,
    register_telegram_webhook_if_configured,
    router as bot_webhook_router,
)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application startup and shutdown resources."""
    await register_telegram_webhook_if_configured()
    yield
    await close_bot_session()
    await close_redis()


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health", tags=["Health"])
    async def health_check() -> dict[str, str]:
        return {"status": "ok", "service": "ai-presentation-backend"}

    app.include_router(auth_router, prefix=settings.API_V1_PREFIX)
    app.include_router(users_router, prefix=settings.API_V1_PREFIX)
    app.include_router(templates_router, prefix=settings.API_V1_PREFIX)
    app.include_router(presentations_router, prefix=settings.API_V1_PREFIX)
    app.include_router(wallet_router, prefix=settings.API_V1_PREFIX)
    app.include_router(payments_router, prefix=settings.API_V1_PREFIX)
    app.include_router(referrals_router, prefix=settings.API_V1_PREFIX)
    app.include_router(academic_router, prefix=settings.API_V1_PREFIX)
    app.include_router(assistant_router, prefix=settings.API_V1_PREFIX)
    app.include_router(documents_router, prefix=settings.API_V1_PREFIX)
    app.include_router(admin_router, prefix=settings.API_V1_PREFIX)
    app.include_router(bot_webhook_router, prefix=settings.API_V1_PREFIX)

    return app


app = create_app()
