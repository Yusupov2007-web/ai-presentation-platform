# AI Taqdimot Platformasi (AI Presentation Platform)

Telegram Bot + Telegram Mini App + Web Platform ekotizimi.

## Joriy bosqich: 1-bosqich (Fondatsiya)
- FastAPI Backend skeleti
- PostgreSQL + SQLAlchemy 2.0 + Alembic migratsiyalari
- Redis ulanishi
- Telegram WebApp `initData` HMAC-SHA256 kriptografik autentifikatsiyasi + JWT (Access/Refresh)
- `Users` va `Wallets` modullari

## Ishga tushirish (Docker)
```bash
cp .env.example .env
docker compose up -d --build
```

## Testlarni ishga tushirish
```bash
cd backend
pytest -v
```
