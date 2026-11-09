
# wishlink

wishlink is a crowdfunding platform for creating wishlists, running campaigns, receiving contributions, and managing subscriptions.

## about this repository

this repository contains the backend code for wishlink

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
