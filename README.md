# wishlink api

fastapi backend for wishlists, contributions, payouts.

## setup

```bash
createdb wishlist_db
psql -d wishlist_db -f migrations/001_wishlist_core.sql
pip install -r requirements.txt
copy env.example .env
```

set `database_url` in `.env` (postgresql+psycopg://…).

```bash
uvicorn main:app --reload
```

docs: http://localhost:8000/docs · health: http://localhost:8000/health

## cover image

multipart on `post` / `put /campaigns`: form fields + optional `cover_image` (jpeg/png/webp/gif, 5mb max). update: `remove_cover=true` to clear.

json: optional `cover_image_url`; `""` clears on update.

without s3, files live in `uploads/` at `/uploads/...`.

## payments (dev)

`payment_dev_mode=true` in `.env`

`post /contributions` → `post /contributions/{id}/checkout` → `post /contributions/{id}/dev-confirm`

campaign becomes `funded` when paid total ≥ goal.

## auth

login returns access + refresh. `post /auth/refresh`, `post /auth/logout`.

with dev mode on, reset/verify tokens may appear in responses (use email in production).
