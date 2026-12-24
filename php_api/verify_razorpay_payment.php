<?php
declare(strict_types=1);

require_once __DIR__ . '/config.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    jsonResponse(['ok' => false, 'error' => 'Method not allowed'], 405);
}

verifyCsrfTokenFromRequest();

$input = json_decode((string) file_get_contents('php://input'), true) ?: $_POST;
$orderNumber = trim((string) ($input['order_number'] ?? ''));
$rzpOrderId  = trim((string) ($input['razorpay_order_id'] ?? ''));
$rzpPayId    = trim((string) ($input['razorpay_payment_id'] ?? ''));
$rzpSig      = trim((string) ($input['razorpay_signature'] ?? ''));

if ($orderNumber === '' || $rzpOrderId === '' || $rzpPayId === '' || $rzpSig === '') {
    jsonResponse(['ok' => false, 'error' => 'Missing Razorpay verification parameters'], 422);
}

$keySecret = envVal('RAZORPAY_KEY_SECRET');
$expectedSig = hash_hmac('sha256', $rzpOrderId . '|' . $rzpPayId, $keySecret);
if (!hash_equals($expectedSig, $rzpSig)) {
    jsonResponse(['ok' => false, 'error' => 'Invalid Razorpay payment signature'], 400);
}

try {
    $pdo = getPdo();
    $stmt = $pdo->prepare('SELECT * FROM orders WHERE order_number = :order_number LIMIT 1');
    $stmt->execute([':order_number' => $orderNumber]);
    $order = $stmt->fetch();

    if (!$order) {
        jsonResponse(['ok' => false, 'error' => 'Order not found'], 404);
    }
    if (!empty($order['gateway_order_id']) && $order['gateway_order_id'] !== $rzpOrderId) {
        jsonResponse(['ok' => false, 'error' => 'Razorpay order ID mismatch'], 400);
    }

    // Server-side API verification of actual payment status & amount
    $paymentDetails = razorpayRequest('GET', '/payments/' . urlencode($rzpPayId));
    $gwStatus = strtolower((string) ($paymentDetails['status'] ?? ''));
    $gwAmountPaise = (int) ($paymentDetails['amount'] ?? 0);
    $expectedPaise = (int) round(((float) $order['total_amount']) * 100);

    if ($gwAmountPaise !== $expectedPaise) {
        jsonResponse(['ok' => false, 'error' => 'Payment amount mismatch'], 400);
    }
    if (!in_array($gwStatus, ['captured', 'authorized'], true)) {
        jsonResponse(['ok' => false, 'error' => "Payment status on gateway is '{$gwStatus}'"], 400);
    }

    $pdo->beginTransaction();

    // Idempotent check
    $dupStmt = $pdo->prepare('SELECT id FROM payments WHERE gateway_payment_id = :pid AND status IN ("paid","succeeded") LIMIT 1');
    $dupStmt->execute([':pid' => $rzpPayId]);
    if ($dupStmt->fetch()) {
        $pdo->commit();
        jsonResponse(['ok' => true, 'already_processed' => true, 'order_number' => $order['order_number']]);
    }

    $targetStatus = ($gwStatus === 'captured') ? 'paid' : 'authorized';
    $methodUsed = strtolower((string) ($paymentDetails['method'] ?? 'razorpay'));
    $cardBrand = $paymentDetails['card']['network'] ?? ($methodUsed === 'upi' ? 'UPI' : strtoupper($methodUsed));
    $cardLast4 = $paymentDetails['card']['last4'] ?? null;

    $updPay = $pdo->prepare(
        'UPDATE payments
         SET gateway_payment_id = :gw_pay_id,
             gateway_signature = :gw_sig,
             payment_method = :method,
             card_brand = :brand,
             card_last4 = :last4,
             status = :status,
             gateway_response_json = :resp_json,
             paid_at = UTC_TIMESTAMP()
         WHERE order_id = :order_id'
    );
    $updPay->execute([
        ':gw_pay_id' => $rzpPayId,
        ':gw_sig' => $rzpSig,
        ':method' => $methodUsed,
        ':brand' => $cardBrand,
        ':last4' => $cardLast4,
        ':status' => $targetStatus,
        ':resp_json' => json_encode($paymentDetails),
        ':order_id' => $order['id'],
    ]);

    if ($targetStatus === 'paid') {
        $pdo->prepare('UPDATE orders SET payment_status = "paid", status = "processing", payment_method = :m WHERE id = :id')
            ->execute([':m' => $methodUsed, ':id' => $order['id']]);
        deductOrderInventoryOnce($pdo, (int) $order['id']);
        $pdo->prepare(
            'INSERT INTO order_tracking_events (order_id, status, location, description)
             VALUES (:oid, "processing", "Payment Verification Desk", :desc)'
        )->execute([':oid' => $order['id'], ':desc' => "Razorpay payment {$rzpPayId} verified ({$methodUsed})."]);
    }

    $pdo->commit();
    jsonResponse(['ok' => true, 'status' => $targetStatus, 'order_number' => $order['order_number']]);
} catch (Throwable $e) {
    if (isset($pdo) && $pdo->inTransaction()) {
        $pdo->rollBack();
    }
    jsonResponse(['ok' => false, 'error' => $e->getMessage()], 500);
}
