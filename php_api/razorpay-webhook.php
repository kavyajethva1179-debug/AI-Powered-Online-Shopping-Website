<?php
declare(strict_types=1);

require_once __DIR__ . '/config.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    jsonResponse(['ok' => false, 'error' => 'Method not allowed'], 405);
}

$rawBody = (string) file_get_contents('php://input');
$receivedSig = $_SERVER['HTTP_X_RAZORPAY_SIGNATURE'] ?? '';
$webhookSecret = envVal('RAZORPAY_WEBHOOK_SECRET');

if ($webhookSecret === '' || $receivedSig === '') {
    jsonResponse(['ok' => false, 'error' => 'Webhook secret or signature missing'], 400);
}

$expectedSig = hash_hmac('sha256', $rawBody, $webhookSecret);
if (!hash_equals($expectedSig, $receivedSig)) {
    jsonResponse(['ok' => false, 'error' => 'Invalid webhook signature'], 401);
}

$payload = json_decode($rawBody, true);
if (!is_array($payload)) {
    jsonResponse(['ok' => false, 'error' => 'Malformed JSON payload'], 400);
}

$eventType = (string) ($payload['event'] ?? '');
$eventId   = $_SERVER['HTTP_X_RAZORPAY_EVENT_ID'] ?? ($eventType . ':' . hash('sha256', $rawBody));
$payEntity = $payload['payload']['payment']['entity'] ?? [];
$ordEntity = $payload['payload']['order']['entity'] ?? [];
$refEntity = $payload['payload']['refund']['entity'] ?? [];

$gwPayId   = $payEntity['id'] ?? ($refEntity['payment_id'] ?? null);
$gwOrderId = $payEntity['order_id'] ?? ($ordEntity['id'] ?? null);

try {
    $pdo = getPdo();
    $pdo->beginTransaction();

    // Prevent duplicate webhook processing
    $chk = $pdo->prepare('SELECT id, status FROM webhook_events WHERE event_id = :eid LIMIT 1');
    $chk->execute([':eid' => $eventId]);
    if ($existing = $chk->fetch()) {
        $pdo->commit();
        jsonResponse(['ok' => true, 'duplicate' => true, 'event_id' => $eventId]);
    }

    $pdo->prepare(
        'INSERT INTO webhook_events (event_id, event_type, gateway, gateway_order_id, gateway_payment_id, signature_valid, status, payload_json)
         VALUES (:eid, :etype, "razorpay", :goid, :gpid, 1, "received", :payload)'
    )->execute([
        ':eid' => $eventId,
        ':etype' => $eventType,
        ':goid' => $gwOrderId,
        ':gpid' => $gwPayId,
        ':payload' => $rawBody,
    ]);

    $payment = null;
    if ($gwPayId) {
        $st = $pdo->prepare('SELECT * FROM payments WHERE gateway_payment_id = :pid LIMIT 1');
        $st->execute([':pid' => $gwPayId]);
        $payment = $st->fetch();
    }
    if (!$payment && $gwOrderId) {
        $st = $pdo->prepare('SELECT * FROM payments WHERE gateway_order_id = :oid LIMIT 1');
        $st->execute([':oid' => $gwOrderId]);
        $payment = $st->fetch();
    }

    if ($payment) {
        if (in_array($eventType, ['payment.captured', 'order.paid'], true)) {
            $pdo->prepare(
                'UPDATE payments SET status = "paid", gateway_payment_id = COALESCE(:gpid, gateway_payment_id),
                 webhook_status = "processed", webhook_event_id = :eid, paid_at = COALESCE(paid_at, UTC_TIMESTAMP())
                 WHERE id = :pid'
            )->execute([':gpid' => $gwPayId, ':eid' => $eventId, ':pid' => $payment['id']]);

            $pdo->prepare('UPDATE orders SET payment_status = "paid", status = IF(status="pending","processing",status) WHERE id = :oid')
                ->execute([':oid' => $payment['order_id']]);
            deductOrderInventoryOnce($pdo, (int) $payment['order_id']);
        } elseif ($eventType === 'payment.authorized') {
            $pdo->prepare(
                'UPDATE payments SET status = IF(status IN ("paid","refunded"), status, "authorized"),
                 gateway_payment_id = COALESCE(:gpid, gateway_payment_id), webhook_status = "processed", webhook_event_id = :eid
                 WHERE id = :pid'
            )->execute([':gpid' => $gwPayId, ':eid' => $eventId, ':pid' => $payment['id']]);
        } elseif ($eventType === 'payment.failed') {
            $pdo->prepare(
                'UPDATE payments SET status = IF(status IN ("paid","refunded"), status, "failed"),
                 gateway_payment_id = COALESCE(:gpid, gateway_payment_id), webhook_status = "processed", webhook_event_id = :eid
                 WHERE id = :pid'
            )->execute([':gpid' => $gwPayId, ':eid' => $eventId, ':pid' => $payment['id']]);
            $pdo->prepare('UPDATE orders SET payment_status = IF(payment_status="paid","paid","failed") WHERE id = :oid')
                ->execute([':oid' => $payment['order_id']]);
        } elseif ($eventType === 'refund.processed') {
            $rfndId = $refEntity['id'] ?? null;
            $rfndAmt = isset($refEntity['amount']) ? ((float) $refEntity['amount']) / 100.0 : (float) $payment['amount'];
            $pdo->prepare(
                'UPDATE payments SET status = "refunded", refund_id = COALESCE(:rid, refund_id), refund_amount = :ramt,
                 refunded_at = COALESCE(refunded_at, UTC_TIMESTAMP()), webhook_status = "processed", webhook_event_id = :eid
                 WHERE id = :pid'
            )->execute([':rid' => $rfndId, ':ramt' => $rfndAmt, ':eid' => $eventId, ':pid' => $payment['id']]);
            $pdo->prepare('UPDATE orders SET payment_status = "refunded", refund_status = "processed" WHERE id = :oid')
                ->execute([':oid' => $payment['order_id']]);
        }
    }

    $pdo->prepare('UPDATE webhook_events SET status = "processed", processed_at = UTC_TIMESTAMP() WHERE event_id = :eid')
        ->execute([':eid' => $eventId]);
    $pdo->commit();
    jsonResponse(['ok' => true, 'event_id' => $eventId, 'event' => $eventType]);
} catch (Throwable $e) {
    if (isset($pdo) && $pdo->inTransaction()) {
        $pdo->rollBack();
    }
    jsonResponse(['ok' => false, 'error' => $e->getMessage()], 500);
}
