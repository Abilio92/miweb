<?php
/*
 * Servidor MCP de solo lectura (transporte Streamable HTTP, respuestas JSON).
 * Expone la información pública de la página: perfil, servicios y honorarios,
 * contacto y preguntas frecuentes. No guarda nada ni envía correos.
 *
 *   POST /spain-business-partner/mcp/index.php     JSON-RPC 2.0 (el CDN de Hostinger rompe los POST a /mcp/)
 *   GET  /spain-business-partner/mcp/server-card   MCP Server Card
 */
declare(strict_types=1);

const BASE = 'https://abiliocaetano.online/spain-business-partner/';
const PROTOCOLS = ['2025-11-25', '2025-06-18', '2025-03-26'];
$ROOT = dirname(__DIR__);
$CARD_FILE = __DIR__ . '/server-card.json';
$card = json_decode((string) file_get_contents($CARD_FILE), true);

header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Accept, If-None-Match, Mcp-Session-Id, Mcp-Protocol-Version, Last-Event-ID');
header('Access-Control-Expose-Headers: ETag, Mcp-Session-Id');

$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';
if ($method === 'OPTIONS') { http_response_code(204); exit; }

/* ---------- Server Card ---------- */
if (isset($_GET['card'])) {
    if ($method !== 'GET' && $method !== 'HEAD') { http_response_code(405); header('Allow: GET, HEAD, OPTIONS'); exit; }
    $body = (string) file_get_contents($CARD_FILE);
    $etag = '"' . substr(sha1($body), 0, 16) . '"';
    header('Content-Type: application/mcp-server-card+json; charset=utf-8');
    header('Cache-Control: public, max-age=3600');
    header('ETag: ' . $etag);
    if (trim($_SERVER['HTTP_IF_NONE_MATCH'] ?? '') === $etag) { http_response_code(304); exit; }
    header('Content-Length: ' . strlen($body));
    if ($method === 'GET') echo $body;
    exit;
}

/* ---------- GET: no hay stream SSE ---------- */
if ($method !== 'POST') {
    $accept = $_SERVER['HTTP_ACCEPT'] ?? '';
    if (stripos($accept, 'text/event-stream') !== false) {
        http_response_code(405); header('Allow: POST, OPTIONS'); exit;
    }
    // Navegador o persona curiosa: una explicación breve.
    header('Content-Type: text/plain; charset=utf-8');
    header('Allow: POST, OPTIONS');
    http_response_code(405);
    $txt = "MCP server (Streamable HTTP, read-only). POST JSON-RPC 2.0 to this URL.\n"
         . "Server Card: " . BASE . "mcp/server-card\n";
    header('Content-Length: ' . strlen($txt));
    echo $txt;
    exit;
}

/* ---------- Datos ---------- */
function md(string $rel): string {
    global $ROOT;
    $f = $ROOT . '/' . $rel;
    return is_file($f) ? (string) file_get_contents($f) : '';
}
// Idiomas y títulos de la sección FAQ: los escribe tools/i18n/traducir.py al generar.
$I18N = json_decode((string) @file_get_contents(__DIR__ . '/langs.json'), true) ?: ['langs' => ['en' => ''], 'faq' => []];
$LANGS = $I18N['langs'];
$FAQ = $I18N['faq'];
$LEGAL = ['aviso-legal' => 'Aviso legal', 'privacidad' => 'Política de privacidad', 'cookies' => 'Política de cookies'];

function section(string $markdown, array $titles): string {
    // Devuelve la sección "## <título>" (primer título que exista) hasta la siguiente "## ".
    foreach ($titles as $t) {
        if (preg_match('/^## ' . preg_quote($t, '/') . '\s*\n(.*?)(?=^## |\z)/msu', $markdown, $m)) {
            return "## $t\n" . rtrim($m[1]) . "\n";
        }
    }
    return '';
}

$contact = [
    'name' => 'Abilio Caetano Barrera',
    'role' => 'Country Partner in Spain',
    'email' => 'hola@abiliocaetano.online',
    'telephone' => '+34600807236',
    'whatsapp' => 'https://wa.me/34600807236',
    'linkedin' => 'https://www.linkedin.com/in/abilio-caetano/',
    'contactForm' => BASE . '#contact',
    'address' => [
        'streetAddress' => 'Avenida Vía Apia, 7, Edificio Ágora, portal A, planta 5, oficina 24',
        'postalCode' => '41016',
        'addressLocality' => 'Sevilla',
        'addressCountry' => 'ES',
    ],
    'areaServed' => 'Spain (offices in Seville and Madrid)',
    'languages' => ['es', 'en'],
];

$services = [
    'offers' => [
        ['name' => 'Country Partner Mandate', 'price' => 'monthly retainer, larger or smaller depending on what the project needs; agreed after the first conversation',
         'terms' => 'Minimum six-month commitment, then renewable three-month extensions.',
         'includes' => 'Direct access by phone, WhatsApp and email; fortnightly 30-minute strategic review; senior judgement; coordination of specialists.'],
        ['name' => 'Execution workstreams', 'price' => 'quoted separately before activation',
         'includes' => 'Legal, engineering, environmental, insurance, tax, laboratory or other specialist work.'],
        ['name' => 'Success fee', 'price' => 'agreed case by case',
         'includes' => 'Only when it makes sense; linked to an objective, measurable milestone defined at the start. Not an automatic percentage of capital invested.'],
        ['name' => 'Partner or Country Manager', 'price' => 'to be agreed',
         'includes' => 'Open to new businesses in Spain as a partner rather than a supplier: contributing capital, taking a key role as Country Manager, or any other structure proposed.'],
    ],
    'notes' => 'Third-party costs are funded in advance or by milestones; nothing is activated without approved scope and budget.',
    'source' => BASE . 'index.md',
];

$tools = [
    [
        'name' => 'get_overview',
        'title' => 'Overview of the Country Partner service',
        'description' => 'Full page content in Markdown: what a Country Partner is, value, who it is for, method, first 90 days, fees, cases, who Abilio Caetano is, FAQ and contact.',
        'inputSchema' => ['type' => 'object', 'properties' => [
            'language' => ['type' => 'string', 'enum' => array_keys($LANGS), 'default' => 'en', 'description' => 'Page language.'],
        ], 'additionalProperties' => false],
        'annotations' => ['readOnlyHint' => true, 'idempotentHint' => true, 'openWorldHint' => false],
    ],
    [
        'name' => 'get_services_and_fees',
        'title' => 'Services and fees',
        'description' => 'Structured list of services and how they are paid (monthly retainer, workstreams, success fee) and the option to join as partner or Country Manager.',
        'inputSchema' => ['type' => 'object', 'properties' => new stdClass(), 'additionalProperties' => false],
        'annotations' => ['readOnlyHint' => true, 'idempotentHint' => true, 'openWorldHint' => false],
    ],
    [
        'name' => 'get_contact',
        'title' => 'Contact details',
        'description' => 'Email, telephone, WhatsApp, LinkedIn, contact form URL and office address.',
        'inputSchema' => ['type' => 'object', 'properties' => new stdClass(), 'additionalProperties' => false],
        'annotations' => ['readOnlyHint' => true, 'idempotentHint' => true, 'openWorldHint' => false],
    ],
    [
        'name' => 'get_faq',
        'title' => 'Frequently asked questions',
        'description' => 'Frequently asked questions and answers, in Markdown.',
        'inputSchema' => ['type' => 'object', 'properties' => [
            'language' => ['type' => 'string', 'enum' => array_keys($LANGS), 'default' => 'en', 'description' => 'Answer language.'],
        ], 'additionalProperties' => false],
        'annotations' => ['readOnlyHint' => true, 'idempotentHint' => true, 'openWorldHint' => false],
    ],
];

function resources(): array {
    global $LANGS, $LEGAL;
    $out = [];
    foreach ($LANGS as $l => $p) {
        $out[] = ['uri' => BASE . $p . 'index.md', 'name' => "page-$l", 'title' => "Country Partner page ($l)", 'mimeType' => 'text/markdown'];
    }
    foreach ($LEGAL as $slug => $t) {
        $out[] = ['uri' => BASE . "$slug/index.md", 'name' => $slug, 'title' => "$t (es)", 'mimeType' => 'text/markdown'];
    }
    $out[] = ['uri' => BASE . 'llms.txt', 'name' => 'llms-txt', 'title' => 'llms.txt', 'mimeType' => 'text/plain'];
    return $out;
}

function lang(array $args): string {
    global $LANGS;
    $l = $args['language'] ?? 'en';
    if (!is_string($l) || !isset($LANGS[$l])) throw new InvalidArgumentException('language must be one of: ' . implode(', ', array_keys($LANGS)));
    return $l;
}

function call_tool(string $name, array $args): array {
    global $LANGS, $contact, $services;
    switch ($name) {
        case 'get_overview':
            $l = lang($args);
            return [['type' => 'text', 'text' => md($LANGS[$l] . 'index.md')]];
        case 'get_services_and_fees':
            return [['type' => 'text', 'text' => json_encode($services, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT)]];
        case 'get_contact':
            return [['type' => 'text', 'text' => json_encode($contact, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT)]];
        case 'get_faq':
            $l = lang($args);
            global $FAQ;
            $s = isset($FAQ[$l]) ? section(md($LANGS[$l] . 'index.md'), [$FAQ[$l]]) : '';
            if ($s === '') $s = md($LANGS[$l] . 'index.md');
            return [['type' => 'text', 'text' => $s]];
    }
    throw new DomainException("Unknown tool: $name");
}

/* ---------- JSON-RPC ---------- */
function reply($id, ?array $result, ?array $error = null): void {
    header('Content-Type: application/json; charset=utf-8');
    header('Cache-Control: no-store');
    $r = ['jsonrpc' => '2.0', 'id' => $id];
    if ($error !== null) $r['error'] = $error; else $r['result'] = $result ?? new stdClass();
    $out = (string) json_encode($r, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_INVALID_UTF8_SUBSTITUTE);
    // Longitud explícita: sin ella, el CDN de Hostinger anuncia "chunked" y el cliente corta.
    header('Content-Length: ' . strlen($out));
    echo $out;
    exit;
}

$raw = (string) file_get_contents('php://input');
if (strlen($raw) > 65536) reply(null, null, ['code' => -32600, 'message' => 'Request too large']);
$msg = json_decode($raw, true);
if (!is_array($msg)) reply(null, null, ['code' => -32700, 'message' => 'Parse error']);
if ($msg !== [] && array_keys($msg) === range(0, count($msg) - 1)) reply(null, null, ['code' => -32600, 'message' => 'Batch requests are not supported']);
if (($msg['jsonrpc'] ?? null) !== '2.0' || !isset($msg['method']) || !is_string($msg['method'])) {
    reply($msg['id'] ?? null, null, ['code' => -32600, 'message' => 'Invalid Request']);
}

// Notificaciones y respuestas del cliente: se aceptan sin cuerpo.
if (!array_key_exists('id', $msg)) { http_response_code(202); exit; }

$id = $msg['id'];
$params = is_array($msg['params'] ?? null) ? $msg['params'] : [];

try {
    switch ($msg['method']) {
        case 'initialize':
            $asked = $params['protocolVersion'] ?? '';
            reply($id, [
                'protocolVersion' => in_array($asked, PROTOCOLS, true) ? $asked : PROTOCOLS[0],
                'capabilities' => $card['capabilities'],
                'serverInfo' => [
                    'name' => $card['name'],
                    'title' => $card['title'],
                    'version' => $card['version'],
                    'websiteUrl' => $card['websiteUrl'],
                ],
                'instructions' => 'Read-only information about Abilio Caetano, Country Partner in Spain for foreign investors and companies. '
                    . 'Use get_overview for the full page, get_services_and_fees for how engagements are paid (and the partner option), get_contact to reach him and get_faq for common questions. '
                    . 'To start a conversation, send the user to ' . BASE . '#contact or the email/phone in get_contact.',
            ]);
        case 'ping':
            reply($id, []);
        case 'tools/list':
            reply($id, ['tools' => $tools]);
        case 'tools/call':
            $name = $params['name'] ?? '';
            $args = is_array($params['arguments'] ?? null) ? $params['arguments'] : [];
            try {
                reply($id, ['content' => call_tool((string) $name, $args), 'isError' => false]);
            } catch (DomainException $e) {
                reply($id, null, ['code' => -32602, 'message' => $e->getMessage()]);
            } catch (InvalidArgumentException $e) {
                reply($id, ['content' => [['type' => 'text', 'text' => $e->getMessage()]], 'isError' => true]);
            }
        case 'resources/list':
            reply($id, ['resources' => resources()]);
        case 'resources/templates/list':
            reply($id, ['resourceTemplates' => []]);
        case 'resources/read':
            $uri = (string) ($params['uri'] ?? '');
            foreach (resources() as $r) {
                if ($r['uri'] === $uri) {
                    $rel = substr($uri, strlen(BASE));
                    reply($id, ['contents' => [['uri' => $uri, 'mimeType' => $r['mimeType'], 'text' => md($rel)]]]);
                }
            }
            reply($id, null, ['code' => -32002, 'message' => 'Resource not found', 'data' => ['uri' => $uri]]);
        case 'prompts/list':
            reply($id, ['prompts' => []]);
        default:
            reply($id, null, ['code' => -32601, 'message' => 'Method not found']);
    }
} catch (Throwable $e) {
    reply($id, null, ['code' => -32603, 'message' => 'Internal error']);
}
