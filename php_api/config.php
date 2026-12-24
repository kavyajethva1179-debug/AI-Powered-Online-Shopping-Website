<?php
declare(strict_types=1);

/**
 * NexaCart PHP 8.2+ Configuration & PDO Database Helper
 * Loads environment variables from ../.env without hardcoding secrets.
 */

if (session_status() === PHP_SESSION_NONE) {
    session_start([
        'cookie_httponly' => true,
        'cookie_samesite' => 'Lax',
        'cookie_secure' => (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off'),
    ]);
}

function loadEnvFile(string $envPath): void
{
    if (!is_file($envPath) || !is_readable($envPath)) {
        return;
    }
    $lines = file($envPath, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES);
    if ($lines === false) {
        return;
    }
    foreach ($lines as $line) {
        $trimmed = trim($line);
        if ($trimmed === '' || str_starts_with($trimmed, '#') || !str_contains($trimmed, '=')) {
            continue;
        }
        [$name, $value] = explode('=', $trimmed, 2);
        $name = trim($name);
        $value = trim($value, " \t\n\r\0\x0B\"'");
        if ($name !== '' && getenv($name) === false) {
            putenv("$name=$value");
            $_ENV[$name] = $value;
        }
    }
}

loadEnvFile(dirname(__DIR__) . DIRECTORY_SEPARATOR . '.env');

function envVal(string $key, string $default = ''): string
{
    $val = getenv($key);
    return ($val === false) ? $default : trim((string) $val);
}

function getPdo(): PDO
{
    static $pdo = null;
    if ($pdo instanceof PDO) {
        return $pdo;
    }

    $host = envVal('MYSQL_HOST', '127.0.0.1');
    $port = envVal('MYSQL_PORT', '3306');
    $db   = envVal('MYSQL_DB', 'nexacart');
    $user = envVal('MYSQL_USER', 'root');
    $pass = envVal('MYSQL_PASSWORD', '');

    $dsn = "mysql:host={$host};port={$port};dbname={$db};charset=utf8mb4";
    $pdo = new PDO($dsn, $user, $pass, [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        PDO::ATTR_EMULATE_PREPARES => false,
    ]);
    return $pdo;
}

function jsonResponse(array $payload, int $statusCode = 200): never
{
    http_response_code($statusCode);
    header('Content-Type: application/json; charset=utf-8');
    header('X-Content-Type-Options: nosniff');
    echo json_encode($payload, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE);
    exit;
}

function verifyCsrfTokenFromRequest(): void
{
    $sessionToken = $_SESSION['csrf_token'] ?? '';
    $headerToken  = $_SERVER['HTTP_X_CSRFTOKEN'] ?? ($_SERVER['HTTP_X_CSRF_TOKEN'] ?? '');
    if ($sessionToken !== '' && (!is_string($headerToken) || !hash_equals($sessionToken, $headerToken))) {
        jsonResponse(['ok' => false, 'error' => 'Invalid CSRF token.'], 403);
    }
}

function razorpayRequest(string $method, string $path, ?array $body = null): array
{
    $keyId     = envVal('RAZORPAY_KEY_ID');
    $keySecret = envVal('RAZORPAY_KEY_SECRET');
    if ($keyId === '' || $keySecret === '') {
        throw new RuntimeException('Razorpay API credentials are not configured on the server.');
    }

    $url = 'https://api.razorpay.com/v1' . $path;
    $ch = curl_init($url);
    if ($ch === false) {
        throw new RuntimeException('Failed to initialize HTTP client for Razorpay API.');
    }

    $headers = ['Content-Type: application/json'];
    curl_setopt_array($ch, [
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_CUSTOMREQUEST => strtoupper($method),
        CURLOPT_USERPWD => $keyId . ':' . $keySecret,
        CURLOPT_HTTPHEADER => $headers,
        CURLOPT_TIMEOUT => 20,
        CURLOPT_SSL_VERIFYPEER => true,
    ]);
    if ($body !== null) {
        curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($body));
    }

    $raw = curl_exec($ch);
    $httpCode = (int) curl_getinfo($ch, CURLINFO_HTTP_CODE);
    $curlErr = curl_error($ch);
    curl_close($ch);

    if ($raw === false) {
        throw new RuntimeException('Razorpay request failed: ' . $curlErr);
    }

    $decoded = json_decode($raw, true);
    if ($httpCode >= 400 || !is_array($decoded)) {
        $msg = $decoded['error']['description'] ?? "Razorpay HTTP {$httpCode}";
        throw new RuntimeException($msg);
    }

    return $decoded;
}

function deductOrderInventoryOnce(PDO $pdo, int $orderId): void
{
    $lockStmt = $pdo->prepare('SELECT id, inventory_deducted FROM orders WHERE id = :id FOR UPDATE');
    $lockStmt->execute([':id' => $orderId]);
    $order = $lockStmt->fetch();
    if (!$order || (int) $order['inventory_deducted'] === 1) {
        return;
    }

    $itemsStmt = $pdo->prepare('SELECT product_id, quantity FROM order_items WHERE order_id = :order_id');
    $itemsStmt->execute([':order_id' => $orderId]);
    $items = $itemsStmt->fetchAll();

    $updProd = $pdo->prepare(
        'UPDATE products
         SET stock_quantity = GREATEST(0, stock_quantity - :qty),
             sales_count = sales_count + :qty2
         WHERE id = :pid'
    );
    foreach ($items as $item) {
        if (!empty($item['product_id'])) {
            $updProd->execute([
                ':qty' => (int) $item['quantity'],
                ':qty2' => (int) $item['quantity'],
                ':pid' => (int) $item['product_id'],
            ]);
        }
    }

    $markOrder = $pdo->prepare('UPDATE orders SET inventory_deducted = 1 WHERE id = :id');
    $markOrder->execute([':id' => $orderId]);
}
