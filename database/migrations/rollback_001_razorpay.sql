-- =============================================================================
-- Rollback 001: Revert Razorpay Migration Columns & Webhook Table
-- =============================================================================
USE nexacart_ecommerce;

DROP TABLE IF EXISTS webhook_events;

ALTER TABLE payments
    DROP INDEX idx_payments_status,
    DROP INDEX idx_payments_gw_order,
    DROP INDEX uq_payments_gw_payment,
    DROP COLUMN refunded_at,
    DROP COLUMN refund_amount,
    DROP COLUMN refund_id,
    DROP COLUMN webhook_event_id,
    DROP COLUMN webhook_status,
    DROP COLUMN gateway_signature,
    DROP COLUMN gateway_payment_id,
    DROP COLUMN gateway_order_id,
    MODIFY COLUMN status ENUM('pending', 'succeeded', 'failed', 'refunded') NOT NULL DEFAULT 'pending',
    MODIFY COLUMN currency VARCHAR(10) NOT NULL DEFAULT 'USD';

ALTER TABLE orders
    DROP INDEX idx_orders_gateway_order,
    DROP COLUMN inventory_deducted,
    DROP COLUMN gateway_order_id,
    DROP COLUMN currency,
    MODIFY COLUMN payment_method ENUM('cod', 'card', 'upi', 'wallet', 'sandbox_gateway') NOT NULL DEFAULT 'sandbox_gateway',
    MODIFY COLUMN payment_status ENUM('pending', 'paid', 'failed', 'refunded') NOT NULL DEFAULT 'pending';
