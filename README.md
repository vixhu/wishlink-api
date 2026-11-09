
# wishlink

wishlink is a personal wishlist crowdfunding platform where users can create wishlists, share them with friends, and receive contributions toward their goals.

## about this repository

this repository contains the backend api for wishlink, built with fastapi and postgresql. it handles user authentication, wishlist campaigns, contributions, payments, and withdrawals.

## setup

```bash
git clone <repository-url>
cd wishlink-api
pip install -r requirements.txt
createdb wishlist_db
psql -d wishlist_db -f migrations/001_wishlist_core.sql
cp env.example .env
```

configure `database_url` in `.env`, then start the server:

```bash
uvicorn main:app --reload
```

api docs: http://localhost:8000/docs
