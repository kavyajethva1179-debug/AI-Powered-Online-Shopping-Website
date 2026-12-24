<?php
declare(strict_types=1);

require_once __DIR__ . '/config.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    jsonResponse(['ok' => false, 'error' => 'Method not allowed'], 405);
}

verifyCsrfTokenFromRequest();

$adminRole = $_SESSION['admin_role'] ?? '';
if (empty($_SESSION['admin_id']) || !in_array($adminRole, ['super_admin', 'manager'], true)) {
    jsonResponse(['ok' => false, 'error' => 'Super Admin or Manager session required to initiate refunds'], 403);
}

$input = json_decode((string) file_get_contents('php://input'), true) ?: $_POST;
$paymentId = (int) ($input['payment_id'] ?? 0);
if ($paymentId <= 0) {
    jsonResponse(['ok' => false, 'error' => 'Valid payment_id required'], 422);
}

try {
    $pdo = getPdo();
    $pdo->beginTransaction();

    $stmt = $pdo->prepare('SELECT * FROM payments WHERE id = :id FOR UPDATE');
    $stmt->execute([':id' => $paymentId]);
    $payment = $stmt->fetch();

    if (!$payment) {
        $pdo->rollBack();
        jsonResponse(['ok' => false, 'error' => 'Payment not found'], 404);
    }
    if ($payment['status'] === 'refunded' || !empty($payment['refund_id'])) {
        $pdo->rollBack();
        jsonResponse(['ok' => false, 'error' => 'Refund already processed for this payment'], 409);
    }
    if (!in_array($payment['status'], ['paid', 'succeeded', 'authorized', 'refund_pending'], true)) {
        $pdo->rollBack();
        jsonResponse(['ok' => false, 'error' => 'Payment status is not eligible for refund'], 422);
    }

    $gwPayId = (string) ($payment['gateway_payment_id'] ?? '');
    if ($gwPayId === '') {
        $pdo->rollBack();
        jsonResponse(['ok' => false, 'error' => 'Gateway payment ID missing'], 422);
    }

    $amountPaise = (int) round(((float) $payment['amount']) * 100);
    $refundResp = razorpayRequest('POST', '/payments/' . urlencode($gwPayId) . '/refund', [
        'amount' => $amountPaise,
        'notes' => ['internal_payment_id' => (string) $paymentId],
    ]);

    $refundId = $refundResp['id'] ?? ('rfnd_' . bin2hex(random_bytes(5)));
    $pdo->prepare(
        'UPDATE payments SET status = "refunded", refund_id = :rid, refund_amount = amount, refunded_at = UTC_TIMESTAMP(),
         gateway_response_json = :resp WHERE id = :id'
    )->execute([':rid' => $refundId, ':resp' => json_encode($refundResp), ':id' => $paymentId]);

    $pdo->prepare('UPDATE orders SET payment_status = "refunded", refund_status = "processed" WHERE id = :oid')
        ->execute([':oid' => $payment['order_id']]);

    $pdo->commit();
    jsonResponse(['ok' => true, 'refund_id' => $refundId, 'status' => 'refunded']);
} catch (Throwable $e) {
    if (isset($pdo) && $pdo->inTransaction()) {
        $pdo->rollBack();
    }
    jsonResponse(['ok' => false, 'error' => $e->getMessage()], 500);
}
