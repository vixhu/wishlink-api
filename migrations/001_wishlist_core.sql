-- Wishlist core schema for PostgreSQL. Run on an empty database.
-- Amounts: minor units (paise for INR).
-- Example: createdb wishlist_db && psql -d wishlist_db -f migrations/001_wishlist_core.sql

CREATE TYPE campaign_status AS ENUM (
    'draft', 'active', 'paused', 'funded', 'completed', 'cancelled'
);
CREATE TYPE contribution_payment_status AS ENUM ('pending', 'paid', 'failed');
CREATE TYPE payment_event_status AS ENUM ('received', 'processed', 'failed');
CREATE TYPE payout_account_type AS ENUM ('bank', 'upi');
CREATE TYPE payout_account_verification_status AS ENUM ('pending', 'verified', 'rejected');
CREATE TYPE payout_status AS ENUM ('pending', 'processing', 'paid', 'failed');

CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(150),
    profile_image VARCHAR(500),
    bio TEXT,
    is_verified BOOLEAN NOT NULL DEFAULT FALSE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    is_admin BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE user_sessions (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    refresh_token_hash CHAR(64) NOT NULL UNIQUE,
    expires_at TIMESTAMP NOT NULL,
    revoked_at TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE campaigns (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    title VARCHAR(200) NOT NULL,
    slug VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    goal_amount BIGINT NOT NULL,
    currency CHAR(3) NOT NULL DEFAULT 'INR',
    product_url VARCHAR(1000),
    status campaign_status NOT NULL DEFAULT 'draft',
    deadline TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT campaigns_goal_amount_positive CHECK (goal_amount > 0)
);

CREATE TABLE campaign_images (
    id BIGSERIAL PRIMARY KEY,
    campaign_id BIGINT NOT NULL,
    image_url VARCHAR(500) NOT NULL,
    is_cover BOOLEAN NOT NULL DEFAULT FALSE,
    sort_order INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE contributions (
    id BIGSERIAL PRIMARY KEY,
    campaign_id BIGINT NOT NULL,
    user_id BIGINT NULL,
    contributor_name VARCHAR(150),
    contributor_email VARCHAR(255),
    amount BIGINT NOT NULL,
    currency CHAR(3) NOT NULL DEFAULT 'INR',
    message TEXT,
    is_anonymous BOOLEAN NOT NULL DEFAULT FALSE,
    payment_status contribution_payment_status NOT NULL DEFAULT 'pending',
    payment_gateway VARCHAR(50),
    gateway_order_id VARCHAR(150) UNIQUE,
    gateway_payment_id VARCHAR(150) UNIQUE,
    idempotency_key VARCHAR(100) NOT NULL UNIQUE,
    paid_at TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT contributions_amount_positive CHECK (amount > 0)
);

CREATE TABLE payment_events (
    id BIGSERIAL PRIMARY KEY,
    event_id VARCHAR(150) NOT NULL UNIQUE,
    payment_gateway VARCHAR(50) NOT NULL,
    gateway_payment_id VARCHAR(150),
    event_type VARCHAR(100) NOT NULL,
    payload JSONB NOT NULL,
    status payment_event_status NOT NULL DEFAULT 'received',
    processed_at TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE payout_accounts (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    gateway_account_id VARCHAR(150) NOT NULL,
    account_type payout_account_type NOT NULL,
    account_last_four VARCHAR(4),
    verification_status payout_account_verification_status NOT NULL DEFAULT 'pending',
    is_default BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_payout_accounts_gateway UNIQUE (gateway_account_id)
);

CREATE TABLE payouts (
    id BIGSERIAL PRIMARY KEY,
    campaign_id BIGINT NOT NULL,
    user_id BIGINT NOT NULL,
    payout_account_id BIGINT NOT NULL,
    amount BIGINT NOT NULL,
    gateway_payout_id VARCHAR(150) UNIQUE,
    status payout_status NOT NULL DEFAULT 'pending',
    processed_at TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT payouts_amount_positive CHECK (amount > 0)
);

CREATE TABLE password_reset_tokens (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    reset_token VARCHAR(255) NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    is_used BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by BIGINT NOT NULL,
    updated_at TIMESTAMP NULL
);

CREATE INDEX ix_password_reset_token ON password_reset_tokens (reset_token);

CREATE TABLE email_verification_tokens (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    token VARCHAR(255) NOT NULL UNIQUE,
    expires_at TIMESTAMP NOT NULL,
    is_used BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX ix_email_verify_user ON email_verification_tokens (user_id);

CREATE OR REPLACE FUNCTION wishlist_set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER tr_users_updated_at
    BEFORE UPDATE ON users FOR EACH ROW EXECUTE PROCEDURE wishlist_set_updated_at();
CREATE TRIGGER tr_campaigns_updated_at
    BEFORE UPDATE ON campaigns FOR EACH ROW EXECUTE PROCEDURE wishlist_set_updated_at();
CREATE TRIGGER tr_campaign_images_updated_at
    BEFORE UPDATE ON campaign_images FOR EACH ROW EXECUTE PROCEDURE wishlist_set_updated_at();
CREATE TRIGGER tr_contributions_updated_at
    BEFORE UPDATE ON contributions FOR EACH ROW EXECUTE PROCEDURE wishlist_set_updated_at();
CREATE TRIGGER tr_payment_events_updated_at
    BEFORE UPDATE ON payment_events FOR EACH ROW EXECUTE PROCEDURE wishlist_set_updated_at();
CREATE TRIGGER tr_payout_accounts_updated_at
    BEFORE UPDATE ON payout_accounts FOR EACH ROW EXECUTE PROCEDURE wishlist_set_updated_at();
CREATE TRIGGER tr_payouts_updated_at
    BEFORE UPDATE ON payouts FOR EACH ROW EXECUTE PROCEDURE wishlist_set_updated_at();
