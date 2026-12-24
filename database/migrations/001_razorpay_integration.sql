-- =============================================================================
-- Migration 001: Real Razorpay Standard Checkout, Webhooks & Refund Support
-- Safe non-destructive migration: preserves all existing users, orders & payments
-- Run ONLY after taking a backup (see database/BACKUP_AND_ROLLBACK.md)
-- =============================================================================
USE nexacart_ecommerce;

-- 1. Extend orders table for Razorpay Order ID, INR currency & inventory idempotency
ALTER TABLE orders
    MODIFY COLUMN payment_status ENUM('pending', 'authorized', 'paid', 'failed', 'cancelled', 'refund_pending', 'refunded') NOT NULL DEFAULT 'pending',
    MODIFY COLUMN payment_method ENUM('cod', 'card', 'upi', 'netbanking', 'wallet', 'razorpay', 'sandbox_gateway') NOT NULL DEFAULT 'razorpay',
    ADD COLUMN currency VARCHAR(10) NOT NULL DEFAULT 'INR' AFTER payment_method,
    ADD COLUMN gateway_order_id VARCHAR(100) NULL AFTER estimated_delivery,
    ADD COLUMN inventory_deducted TINYINT(1) NOT NULL DEFAULT 0 AFTER gateway_order_id,
    ADD INDEX idx_orders_gateway_order (gateway_order_id);

-- Backfill inventory_deducted=1 for existing non-cancelled orders already processed
UPDATE orders
SET inventory_deducted = 1
WHERE status IN ('processing', 'shipped', 'delivered', 'return_requested', 'returned');

-- 2. Extend payments table for Razorpay Order/Payment/Signature/Webhook/Refund tracking
ALTER TABLE payments
    MODIFY COLUMN currency VARCHAR(10) NOT NULL DEFAULT 'INR',
    MODIFY COLUMN status ENUM('pending', 'authorized', 'succeeded', 'captured', 'failed', 'cancelled', 'refund_pending', 'refunded') NOT NULL DEFAULT 'pending',
    ADD COLUMN gateway_order_id VARCHAR(100) NULL AFTER gateway,
    ADD COLUMN gateway_payment_id VARCHAR(100) NULL AFTER gateway_order_id,
    ADD COLUMN gateway_signature VARCHAR(255) NULL AFTER gateway_payment_id,
    ADD COLUMN webhook_status ENUM('none', 'received', 'processed', 'ignored', 'failed') NOT NULL DEFAULT 'none' AFTER status,
    ADD COLUMN webhook_event_id VARCHAR(120) NULL AFTER webhook_status,
    ADD COLUMN refund_id VARCHAR(100) NULL AFTER webhook_event_id,
    ADD COLUMN refund_amount DECIMAL(10, 2) NULL AFTER refund_id,
    ADD COLUMN refunded_at DATETIME NULL AFTER refund_amount,
    ADD UNIQUE KEY uq_payments_gw_payment (gateway_payment_id),
    ADD KEY idx_payments_gw_order (gateway_order_id),
    ADD KEY idx_payments_status (status);

-- 3. Create idempotent webhook_events table
CREATE TABLE IF NOT EXISTS webhook_events (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    event_id VARCHAR(120) NOT NULL,
    event_type VARCHAR(80) NOT NULL,
    gateway VARCHAR(40) NOT NULL DEFAULT 'razorpay',
    gateway_order_id VARCHAR(100) NULL,
    gateway_payment_id VARCHAR(100) NULL,
    signature_valid TINYINT(1) NOT NULL DEFAULT 0,
    status VARCHAR(30) NOT NULL DEFAULT 'received',
    payload_json JSON NULL,
    error_message VARCHAR(500) NULL,
    processed_at DATETIME NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_webhook_event_id (event_id),
    KEY idx_webhook_type (event_type),
    KEY idx_webhook_gw_order (gateway_order_id),
    KEY idx_webhook_gw_payment (gateway_payment_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
