# Telegram P2P Marketplace Bot Monorepo

This workspace is organized as a monorepo with a Python bot backend and a React/Next.js Telegram Mini App frontend.

## Layout

- `backend/` - aiogram v3 bot, async SQLAlchemy models, PostgreSQL persistence, escrow chat relay
- `frontend/` - Telegram Web App / Mini App UI built with Next.js

## Core Flow

1. A seller creates a listing.
2. A buyer funds or reserves an order.
3. The bot opens an anonymous escrow room tied to the order.
4. Messages are stored in PostgreSQL and relayed through the bot to the opposite party.
5. Admins can inspect room history for disputes.

## Secrets

Create a local `.env` on the server or workstation and do not commit it. The repository keeps only `.env.example` with placeholders.

## Run On Amazon Linux

This workspace is already structured to run on Amazon Linux without changing the codebase architecture.

Backend API:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install .
uvicorn app.api.main:app --host 0.0.0.0 --port 8000
```

Telegram bot:

```bash
cd backend
source .venv/bin/activate
python -m app.main
```

Optional Flask status app:

```bash
cd backend
source .venv/bin/activate
gunicorn app.flask_app:app --bind 0.0.0.0:8080
```

Frontend:

```bash
cd frontend
npm install
npm run build
npm run start
```

Use the existing `backend/.env.example` and `frontend/.env.example` files as the starting point for environment variables.
