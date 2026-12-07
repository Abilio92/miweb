<?php
// Recibe el formulario de /spain-business-partner/ y lo envía por correo a hola@abiliocaetano.online.
// Si el correo falla, guarda una copia fuera de la carpeta pública para no perder el contacto.
declare(strict_types=1);
header('Content-Type: application/json; charset=utf-8');
header('X-Robots-Tag: noindex');

const DESTINO = 'hola@abiliocaetano.online';
const REMITENTE = 'hola@abiliocaetano.online';

function responder(int $code, array $body): void {
    http_response_code($code);
    echo json_encode($body, JSON_UNESCAPED_UNICODE);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    responder(405, ['ok' => false, 'error' => 'Método no permitido']);
}

// Solo desde la propia web.
$origen = $_SERVER['HTTP_ORIGIN'] ?? ($_SERVER['HTTP_REFERER'] ?? '');
if ($origen !== '' && !preg_match('#^https://(www\.)?abiliocaetano\.online(/|$)#', $origen)) {
    responder(403, ['ok' => false, 'error' => 'Origen no permitido']);
}

// Campo trampa: los bots lo rellenan, las personas no lo ven.
if (!empty($_POST['empresa_web'])) {
    responder(200, ['ok' => true]);
}

$campo = static function (string $k, int $max = 300): string {
    $v = $_POST[$k] ?? '';
    if (is_array($v)) { $v = implode(', ', $v); }
    $v = trim(str_replace(["\r", "\0"], '', (string) $v));
    return mb_substr($v, 0, $max);
};

$datos = [
    'Nombre'       => $campo('name', 120),
    'Correo'       => $campo('email', 160),
    'Teléfono'     => $campo('phone', 40),
    'Empresa'      => $campo('company', 200),
    'Web'          => $campo('website', 200),
    'País / sede'  => $campo('country', 120),
    'Sector'       => $campo('sector', 120),
    'Objetivo'     => $campo('goal', 40),
    'Dimensión'    => $campo('size', 40),
    'Momento'      => $campo('timing', 40),
    'Bloqueo'      => $campo('blocker', 3000),
    'Apoyo'        => isset($_POST['support']) ? $campo('support', 200) : '',
];

if ($datos['Nombre'] === '' || $datos['Empresa'] === '' || !filter_var($datos['Correo'], FILTER_VALIDATE_EMAIL)) {
    responder(422, ['ok' => false, 'error' => 'Faltan el nombre, la empresa o un correo válido']);
}
if (($_POST['privacidad'] ?? '') !== 'si') {
    responder(422, ['ok' => false, 'error' => 'Hace falta aceptar la política de privacidad']);
}

// Límite sencillo: 5 envíos por IP y hora.
$privado = dirname(__DIR__, 3) . '/spain-business-partner-privado';
if (!is_dir($privado)) { @mkdir($privado, 0700, true); }
$ipHash = hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . 'cp-salt');
$rl = "$privado/rl-" . substr($ipHash, 0, 16) . '.json';
$marcas = is_file($rl) ? array_filter((array) json_decode((string) file_get_contents($rl), true), fn($t) => $t > time() - 3600) : [];
if (count($marcas) >= 5) {
    responder(429, ['ok' => false, 'error' => 'Demasiados envíos. Prueba más tarde.']);
}
$marcas[] = time();
@file_put_contents($rl, json_encode(array_values($marcas)));

$cuerpo = "Nueva consulta desde abiliocaetano.online/spain-business-partner/\n\n";
foreach ($datos as $k => $v) {
    if ($v !== '') { $cuerpo .= str_pad($k . ':', 14) . ' ' . $v . "\n"; }
}
$cuerpo .= "\nConsentimiento de privacidad: sí · " . date('d/m/Y H:i') . "\n";

$asunto = 'Country Partner · ' . $datos['Empresa'] . ' (' . ($datos['Objetivo'] ?: 'consulta') . ')';
$asunto = '=?UTF-8?B?' . base64_encode($asunto) . '?=';
$nombreSeguro = preg_replace('/[^\p{L}\p{N} .\-]/u', '', $datos['Nombre']);
$cabeceras = implode("\r\n", [
    'From: Web Country Partner <' . REMITENTE . '>',
    'Reply-To: ' . '=?UTF-8?B?' . base64_encode($nombreSeguro) . '?= <' . $datos['Correo'] . '>',
    'MIME-Version: 1.0',
    'Content-Type: text/plain; charset=UTF-8',
    'Content-Transfer-Encoding: 8bit',
]);

$enviado = @mail(DESTINO, $asunto, $cuerpo, $cabeceras, '-f' . REMITENTE);

// Copia de seguridad (fuera de public_html) siempre: si el correo se pierde, el contacto no.
@file_put_contents("$privado/consultas.jsonl",
    json_encode(['fecha' => date('c'), 'enviado' => $enviado] + $datos, JSON_UNESCAPED_UNICODE) . "\n", FILE_APPEND | LOCK_EX);

if (!$enviado) {
    responder(502, ['ok' => false, 'error' => 'No se pudo enviar el correo']);
}
responder(200, ['ok' => true]);
