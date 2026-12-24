<?php
declare(strict_types=1);

require_once __DIR__ . '/config.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    jsonResponse(['ok' => false, 'error' => 'Method not allowed'], 405);
}

verifyCsrfTokenFromRequest();

$input = json_decode((string) file_get_contents('php://input'), true) ?: $_POST;
$orderNumber = trim((string) ($input['order_number'] ?? ''));
if ($orderNumber === '') {
    jsonResponse(['ok' => false, 'error' => 'order_number is required'], 422);
}

try {
    $pdo = getPdo();
    $stmt = $pdo->prepare(
        'SELECT id, order_number, user_id, total_amount, currency, payment_status, gateway_order_id, shipping_full_name, shipping_email, shipping_phone
         FROM orders WHERE order_number = :order_number LIMIT 1'
    );
    $stmt->execute([':order_number' => $orderNumber]);
    $order = $stmt->fetch();

    if (!$order) {
        jsonResponse(['ok' => false, 'error' => 'Order not found'], 404);
    }
    if ($order['payment_status'] === 'paid') {
        jsonResponse(['ok' => false, 'error' => 'Order is already paid'], 409);
    }

    $amountPaise = (int) round(((float) $order['total_amount']) * 100);
    if ($amountPaise < 100) {
        jsonResponse(['ok' => false, 'error' => 'Order amount must be at least INR 1.00 (100 paise).'], 422);
    }

    $gatewayOrderId = $order['gateway_order_id'] ?? '';
    if ($gatewayOrderId === '') {
        $rzpOrder = razorpayRequest('POST', '/orders', [
            'amount' => $amountPaise,
            'currency' => $order['currency'] ?: 'INR',
            'receipt' => substr($order['order_number'], 0, 40),
            'notes' => ['internal_order' => $order['order_number']],
        ]);
        $gatewayOrderId = $rzpOrder['id'];

        $pdo->beginTransaction();
        $pdo->prepare('UPDATE orders SET gateway_order_id = :gw_id WHERE id = :id')
            ->execute([':gw_id' => $gatewayOrderId, ':id' => $order['id']]);
        $pdo->prepare(
            'INSERT INTO payments (order_id, user_id, transaction_id, gateway, gateway_order_id, payment_method, amount, currency, status)
             VALUES (:order_id, :user_id, :tx_id, "razorpay", :gw_id, "razorpay", :amount, :currency, "pending")
             ON DUPLICATE KEY UPDATE gateway_order_id = VALUES(gateway_order_id)'
        )->execute([
            ':order_id' => $order['id'],
            ':user_id' => $order['user_id'],
            ':tx_id' => 'TXN-' . strtoupper(bin2hex(random_bytes(5))),
            ':gw_id' => $gatewayOrderId,
            ':amount' => $order['total_amount'],
            ':currency' => $order['currency'] ?: 'INR',
        ]);
        $pdo->commit();
    }

    jsonResponse([
        'ok' => true,
        'order_number' => $order['order_number'],
        'gateway_order_id' => $gatewayOrderId,
        'amount_paise' => $amountPaise,
        'currency' => $order['currency'] ?: 'INR',
        'key_id' => envVal('RAZORPAY_KEY_ID'),
    ]);
} catch (Throwable $e) {
    if (isset($pdo) && $pdo->inTransaction()) {
        $pdo->rollBack();
    }
    jsonResponse(['ok' => false, 'error' => $e->getMessage()], 500);
}
