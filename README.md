# Telegram P2P Marketplace Bot Monorepo

This workspace is organized as a monorepo with a Python bot backend and a React/Next.js Telegram Mini App frontend.

## Layout

- `backend/` - aiogram v3 bot, async SQLAlchemy models, PostgreSQL persistence, escrow chat relay
- `frontend/` - Telegram Web App / Mini App UI built with Next.js

## Core Flow

1. A seller creates a listing (via the bot /sell command or the Mini App "Create listing" form).
2. A buyer places an order against a listing (via the bot /buy <listing_id> command or the Mini App "Buy / Open Order" flow), which creates an order record in the backend.
3. The bot opens an anonymous escrow room tied to the order (the same "Open Secure Chat" action is available from the bot and Mini App).
4. Messages are stored in PostgreSQL and relayed through the bot to the opposite party.
5. Admins moderate listings and disputes using the Admin Mini App dashboard or admin bot commands; disputes can be resolved by releasing funds or refunding through admin actions.

## Implemented features (this repository now supports)

- Full listing lifecycle:
  - Create listings from the Mini App (Create listing form uploads images and posts to POST /api/listings).
  - Create listings from the bot via `/sell` (aiogram FSM flow).
  - Update and delete listings via PATCH/DELETE /api/listings/{id} (owner or admin).
  - Admin moderation endpoints: PATCH /api/listings/{id}/approve and /reject and GET /api/admin/listings.

- Orders and escrow:
  - Buyers can create orders via the Mini App (POST /api/orders) or the bot `/buy <listing_id>` command.
  - GET /api/orders/mine returns orders for the authenticated user (buyer or seller).
  - The bot and Mini App surface the same "Open Secure Chat" callback (chat:open:{order_id}) so the existing escrow chat flow works unchanged.

- Media uploads for listings:
  - POST /api/uploads accepts image files (max 6 files, 5MB each) and returns URLs under /uploads/ for use in listings.
  - The Mini App uploads images, shows local previews and publishes listings with image galleries.

- Admin Mini App dashboard:
  - Admins can review pending listings and disputes from the Mini App and take approve/reject/resolve actions.

## Run locally

See the existing instructions below to run backend, bot and frontend locally. Ensure you populate environment variables in `backend/.env` and `frontend/.env`.

## Notes and next steps

- CI: a basic GitHub Actions workflow was added that installs backend deps and runs pytest (no DB required for the current test set) and builds the frontend. Adjust to your environment as needed.
- Production uploads: currently files are stored on the backend filesystem (`/uploads`). For production, it's recommended to use S3 or another object store with signed URLs and CDN.
- Security: do not commit tokens or secrets. Revoke any PATs accidentally leaked.
