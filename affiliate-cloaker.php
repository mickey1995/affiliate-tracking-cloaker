<?php
/**
 * Agent 6 Affiliate Link Cloaker for aiflow.to
 * Professional affiliate link management and tracking
 */

class AffiliateLinkCloaker {
    private $config;
    private $db;
    private $baseUrl;
    
    public function __construct($config = []) {
        $this->config = array_merge([
            'base_path' => '/go/',
            'redirect_delay' => 0,
            'track_clicks' => true,
            'log_file' => 'affiliate_clicks.log',
            'database_file' => 'affiliate_links.db'
        ], $config);
        
        $this->baseUrl = 'https://' . $_SERVER['HTTP_HOST'];
        $this->initDatabase();
    }
    
    private function initDatabase() {
        try {
            $this->db = new SQLite3($this->config['database_file']);
            
            // Create tables if they don't exist
            $this->db->exec('
                CREATE TABLE IF NOT EXISTS affiliate_links (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    slug TEXT UNIQUE NOT NULL,
                    destination_url TEXT NOT NULL,
                    product_name TEXT,
                    affiliate_network TEXT,
                    campaign_id TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    clicks INTEGER DEFAULT 0,
                    conversions INTEGER DEFAULT 0,
                    revenue REAL DEFAULT 0,
                    status TEXT DEFAULT "active"
                )
            ');
            
            $this->db->exec('
                CREATE TABLE IF NOT EXISTS click_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    slug TEXT NOT NULL,
                    ip_address TEXT,
                    user_agent TEXT,
                    referrer TEXT,
                    country TEXT,
                    city TEXT,
                    device_type TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    converted BOOLEAN DEFAULT FALSE,
                    conversion_value REAL DEFAULT 0
                )
            ');
            
            $this->db->exec('
                CREATE INDEX IF NOT EXISTS idx_slug ON affiliate_links(slug);
                CREATE INDEX IF NOT EXISTS idx_click_timestamp ON click_logs(timestamp);
            ');
            
        } catch (Exception $e) {
            error_log("Database initialization failed: " . $e->getMessage());
        }
    }
    
    public function addLink($slug, $destinationUrl, $productData = []) {
        try {
            $stmt = $this->db->prepare('
                INSERT OR REPLACE INTO affiliate_links 
                (slug, destination_url, product_name, affiliate_network, campaign_id, updated_at)
                VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ');
            
            $stmt->bindValue(1, $slug, SQLITE3_TEXT);
            $stmt->bindValue(2, $destinationUrl, SQLITE3_TEXT);
            $stmt->bindValue(3, $productData['product_name'] ?? '', SQLITE3_TEXT);
            $stmt->bindValue(4, $productData['affiliate_network'] ?? '', SQLITE3_TEXT);
            $stmt->bindValue(5, $productData['campaign_id'] ?? '', SQLITE3_TEXT);
            
            $result = $stmt->execute();
            
            if ($result) {
                $this->logEvent("Added/Updated affiliate link: {$slug} -> {$destinationUrl}");
                return true;
            }
            
        } catch (Exception $e) {
            error_log("Failed to add affiliate link: " . $e->getMessage());
        }
        
        return false;
    }
    
    public function redirect($slug) {
        try {
            // Get link data
            $stmt = $this->db->prepare('
                SELECT * FROM affiliate_links WHERE slug = ? AND status = "active"
            ');
            $stmt->bindValue(1, $slug, SQLITE3_TEXT);
            $result = $stmt->execute();
            
            $link = $result->fetchArray(SQLITE3_ASSOC);
            
            if (!$link) {
                $this->send404();
                return;
            }
            
            // Log the click
            $clickId = $this->logClick($slug, $link);
            
            // Update click count
            $this->updateClickCount($slug);
            
            // Send tracking data to Agent 6
            $this->sendTrackingData($link, $clickId);
            
            // Perform redirect
            $this->performRedirect($link['destination_url']);
            
        } catch (Exception $e) {
            error_log("Redirect failed for slug {$slug}: " . $e->getMessage());
            $this->send404();
        }
    }
    
    private function logClick($slug, $link) {
        if (!$this->config['track_clicks']) {
            return null;
        }
        
        try {
            $stmt = $this->db->prepare('
                INSERT INTO click_logs 
                (slug, ip_address, user_agent, referrer, country, city, device_type)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ');
            
            $stmt->bindValue(1, $slug, SQLITE3_TEXT);
            $stmt->bindValue(2, $_SERVER['REMOTE_ADDR'] ?? '', SQLITE3_TEXT);
            $stmt->bindValue(3, $_SERVER['HTTP_USER_AGENT'] ?? '', SQLITE3_TEXT);
            $stmt->bindValue(4, $_SERVER['HTTP_REFERER'] ?? '', SQLITE3_TEXT);
            $stmt->bindValue(5, $this->getCountry(), SQLITE3_TEXT);
            $stmt->bindValue(6, $this->getCity(), SQLITE3_TEXT);
            $stmt->bindValue(7, $this->getDeviceType(), SQLITE3_TEXT);
            
            $stmt->execute();
            return $this->db->lastInsertRowID();
            
        } catch (Exception $e) {
            error_log("Failed to log click: " . $e->getMessage());
            return null;
        }
    }
    
    private function updateClickCount($slug) {
        try {
            $stmt = $this->db->prepare('
                UPDATE affiliate_links SET clicks = clicks + 1 WHERE slug = ?
            ');
            $stmt->bindValue(1, $slug, SQLITE3_TEXT);
            $stmt->execute();
        } catch (Exception $e) {
            error_log("Failed to update click count: " . $e->getMessage());
        }
    }
    
    private function sendTrackingData($link, $clickId) {
        $trackingData = [
            'event_id' => 'click_' . time() . '_' . uniqid(),
            'timestamp' => date('c'),
            'conversion_type' => 'click',
            'value' => 0,
            'source' => parse_url($_SERVER['HTTP_REFERER'] ?? '', PHP_URL_PATH) ?? 'direct',
            'medium' => 'affiliate_link',
            'campaign' => $link['campaign_id'] ?? 'general',
            'content_id' => $link['slug'],
            'user_id' => $this->getUserId(),
            'referrer' => $_SERVER['HTTP_REFERER'] ?? '',
            'device' => $this->getDeviceType(),
            'location' => $this->getCountry(),
            'product_id' => $link['product_name'],
            'click_id' => $clickId,
            'destination_url' => $link['destination_url']
        ];
        
        // Send to Agent 6 tracking endpoint
        $this->postJson($this->baseUrl . '/api/track-conversion', $trackingData);
    }
    
    private function performRedirect($destinationUrl) {
        if ($this->config['redirect_delay'] > 0) {
            // Show intermediate page with delay
            $this->showRedirectPage($destinationUrl);
        } else {
            // Immediate redirect
            header('HTTP/1.1 301 Moved Permanently');
            header('Location: ' . $destinationUrl);
            exit();
        }
    }
    
    private function showRedirectPage($destinationUrl) {
        $delay = $this->config['redirect_delay'];
        $pageTitle = "Redirecting...";
        
        echo <<<HTML
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{$pageTitle}</title>
    <style>
        body { 
            font-family: Arial, sans-serif; 
            display: flex; 
            justify-content: center; 
            align-items: center; 
            min-height: 100vh; 
            margin: 0; 
            background: #f5f5f5; 
        }
        .redirect-container { 
            text-align: center; 
            padding: 40px; 
            background: white; 
            border-radius: 10px; 
            box-shadow: 0 4px 20px rgba(0,0,0,0.1);
            max-width: 500px;
        }
        .spinner { 
            border: 4px solid #f3f3f3; 
            border-top: 4px solid #007bff; 
            border-radius: 50%; 
            width: 50px; 
            height: 50px; 
            animation: spin 1s linear infinite; 
            margin: 20px auto; 
        }
        @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
        .countdown { font-size: 24px; font-weight: bold; color: #007bff; margin: 20px 0; }
        .link-info { 
            background: #f8f9fa; 
            padding: 15px; 
            border-radius: 5px; 
            margin: 20px 0; 
            font-family: monospace; 
            word-break: break-all;
            font-size: 14px;
        }
    </style>
</head>
<body>
    <div class="redirect-container">
        <h2>🔗 Redirecting to Partner Site</h2>
        <p>You are being redirected to our trusted partner's website.</p>
        <div class="spinner"></div>
        <div class="countdown" id="countdown">{$delay}</div>
        <p>If you are not redirected automatically, 
           <a href="{$destinationUrl}" target="_blank">click here</a>.</p>
        <div class="link-info">
            <strong>Destination:</strong><br>
            {$destinationUrl}
        </div>
    </div>

    <script>
        let countdown = {$delay};
        const countdownEl = document.getElementById('countdown');
        
        const timer = setInterval(() => {
            countdown--;
            countdownEl.textContent = countdown;
            
            if (countdown <= 0) {
                clearInterval(timer);
                window.location.href = '{$destinationUrl}';
            }
        }, 1000);
        
        // Manual redirect option
        document.addEventListener('click', (e) => {
            if (e.target.tagName === 'A') {
                clearInterval(timer);
            }
        });
    </script>
</body>
</html>
HTML;
        exit();
    }
    
    private function send404() {
        header('HTTP/1.0 404 Not Found');
        echo <<<HTML
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Link Not Found</title>
    <style>
        body { font-family: Arial, sans-serif; text-align: center; padding: 50px; }
        .error-container { max-width: 500px; margin: 0 auto; }
        h1 { color: #dc3545; }
        a { color: #007bff; text-decoration: none; }
        a:hover { text-decoration: underline; }
    </style>
</head>
<body>
    <div class="error-container">
        <h1>404 - Link Not Found</h1>
        <p>The affiliate link you're looking for doesn't exist or has been deactivated.</p>
        <p><a href="/">Return to Homepage</a></p>
    </div>
</body>
</html>
HTML;
        exit();
    }
    
    public function recordConversion($slug, $value = 0, $conversionData = []) {
        try {
            // Update link conversion data
            $stmt = $this->db->prepare('
                UPDATE affiliate_links 
                SET conversions = conversions + 1, revenue = revenue + ? 
                WHERE slug = ?
            ');
            $stmt->bindValue(1, $value, SQLITE3_FLOAT);
            $stmt->bindValue(2, $slug, SQLITE3_TEXT);
            $stmt->execute();
            
            // Update click log
            if (!empty($conversionData['click_id'])) {
                $stmt = $this->db->prepare('
                    UPDATE click_logs 
                    SET converted = TRUE, conversion_value = ? 
                    WHERE id = ?
                ');
                $stmt->bindValue(1, $value, SQLITE3_FLOAT);
                $stmt->bindValue(2, $conversionData['click_id'], SQLITE3_INTEGER);
                $stmt->execute();
            }
            
            // Send conversion data to Agent 6
            $trackingData = [
                'event_id' => 'conversion_' . time() . '_' . uniqid(),
                'timestamp' => date('c'),
                'conversion_type' => $conversionData['type'] ?? 'sale',
                'value' => $value,
                'source' => $conversionData['source'] ?? 'affiliate_link',
                'medium' => 'affiliate',
                'campaign' => $conversionData['campaign'] ?? 'general',
                'content_id' => $slug,
                'user_id' => $this->getUserId(),
                'device' => $this->getDeviceType(),
                'location' => $this->getCountry(),
                'product_id' => $conversionData['product_id'] ?? '',
                'click_id' => $conversionData['click_id'] ?? null
            ];
            
            $this->postJson($this->baseUrl . '/api/track-conversion', $trackingData);
            
            $this->logEvent("Conversion recorded: {$slug} - Value: {$value}");
            return true;
            
        } catch (Exception $e) {
            error_log("Failed to record conversion: " . $e->getMessage());
            return false;
        }
    }
    
    public function getLinkStats($slug = null) {
        try {
            if ($slug) {
                $stmt = $this->db->prepare('
                    SELECT * FROM affiliate_links WHERE slug = ?
                ');
                $stmt->bindValue(1, $slug, SQLITE3_TEXT);
                $result = $stmt->execute();
                return $result->fetchArray(SQLITE3_ASSOC);
            } else {
                $result = $this->db->query('
                    SELECT * FROM affiliate_links ORDER BY clicks DESC
                ');
                $stats = [];
                while ($row = $result->fetchArray(SQLITE3_ASSOC)) {
                    $stats[] = $row;
                }
                return $stats;
            }
        } catch (Exception $e) {
            error_log("Failed to get link stats: " . $e->getMessage());
            return null;
        }
    }
    
    public function generateReport($startDate, $endDate) {
        try {
            $stmt = $this->db->prepare('
                SELECT 
                    al.slug,
                    al.destination_url,
                    al.product_name,
                    al.clicks,
                    al.conversions,
                    al.revenue,
                    COUNT(cl.id) as tracked_clicks,
                    SUM(CASE WHEN cl.converted = 1 THEN 1 ELSE 0 END) as tracked_conversions,
                    SUM(cl.conversion_value) as tracked_revenue
                FROM affiliate_links al
                LEFT JOIN click_logs cl ON al.slug = cl.slug 
                    AND cl.timestamp BETWEEN ? AND ?
                WHERE al.status = "active"
                GROUP BY al.slug
                ORDER BY al.clicks DESC
            ');
            
            $stmt->bindValue(1, $startDate, SQLITE3_TEXT);
            $stmt->bindValue(2, $endDate, SQLITE3_TEXT);
            $result = $stmt->execute();
            
            $report = [];
            while ($row = $result->fetchArray(SQLITE3_ASSOC)) {
                $report[] = $row;
            }
            
            return $report;
            
        } catch (Exception $e) {
            error_log("Failed to generate report: " . $e->getMessage());
            return [];
        }
    }
    
    // Helper methods
    private function getCountry() {
        // Use IP geolocation service or database
        // For now, return placeholder
        return 'US';
    }
    
    private function getCity() {
        // Use IP geolocation service or database
        // For now, return placeholder
        return 'Unknown';
    }
    
    private function getDeviceType() {
        $userAgent = $_SERVER['HTTP_USER_AGENT'] ?? '';
        
        if (preg_match('/mobile|android|iphone|ipad/i', $userAgent)) {
            return preg_match('/ipad|tablet/i', $userAgent) ? 'tablet' : 'mobile';
        }
        
        return 'desktop';
    }
    
    private function getUserId() {
        // Get user ID from cookie or session
        return isset($_COOKIE['aiflow_user_id']) ? $_COOKIE['aiflow_user_id'] : 'anonymous';
    }
    
    private function postJson($url, $data) {
        $ch = curl_init($url);
        curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
        curl_setopt($ch, CURLOPT_POST, true);
        curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($data));
        curl_setopt($ch, CURLOPT_HTTPHEADER, [
            'Content-Type: application/json',
            'User-Agent: AIFlow-Affiliate-Cloaker/1.0'
        ]);
        curl_setopt($ch, CURLOPT_TIMEOUT, 10);
        
        $response = curl_exec($ch);
        $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
        curl_close($ch);
        
        if ($httpCode !== 200) {
            error_log("Failed to send tracking data. HTTP Code: {$httpCode}");
        }
        
        return $response;
    }
    
    private function logEvent($message) {
        $timestamp = date('Y-m-d H:i:s');
        $logMessage = "[{$timestamp}] {$message}\n";
        file_put_contents($this->config['log_file'], $logMessage, FILE_APPEND | LOCK_EX);
    }
}

// Initialize and handle current request
$cloaker = new AffiliateLinkCloaker();

// Handle the current request based on URL path
$requestUri = $_SERVER['REQUEST_URI'] ?? '';
$path = parse_url($requestUri, PHP_URL_PATH);

// Extract slug from /go/slug pattern
if (strpos($path, '/go/') === 0) {
    $slug = substr($path, 4);
    if (!empty($slug)) {
        $cloaker->redirect($slug);
        exit();
    }
}

// API endpoints for management
if (strpos($path, '/api/affiliate/') === 0) {
    header('Content-Type: application/json');
    
    switch ($_SERVER['REQUEST_METHOD']) {
        case 'POST':
            // Add new affiliate link
            $input = json_decode(file_get_contents('php://input'), true);
            if ($cloaker->addLink($input['slug'], $input['destination_url'], $input['product_data'] ?? [])) {
                echo json_encode(['success' => true, 'message' => 'Affiliate link added successfully']);
            } else {
                echo json_encode(['success' => false, 'message' => 'Failed to add affiliate link']);
            }
            break;
            
        case 'GET':
            // Get link statistics
            $slug = $_GET['slug'] ?? null;
            $stats = $cloaker->getLinkStats($slug);
            echo json_encode(['success' => true, 'data' => $stats]);
            break;
            
        default:
            http_response_code(405);
            echo json_encode(['success' => false, 'message' => 'Method not allowed']);
    }
    exit();
}

// Conversion tracking endpoint for external services
if ($path === '/api/track-conversion' && $_SERVER['REQUEST_METHOD'] === 'POST') {
    $input = json_decode(file_get_contents('php://input'), true);
    
    if (!empty($input['content_id']) && !empty($input['conversion_type']) && $input['conversion_type'] !== 'click') {
        // Record conversion for affiliate link
        $cloaker->recordConversion(
            $input['content_id'],
            $input['value'] ?? 0,
            [
                'type' => $input['conversion_type'],
                'source' => $input['source'] ?? '',
                'campaign' => $input['campaign'] ?? '',
                'product_id' => $input['product_id'] ?? '',
                'click_id' => $input['click_id'] ?? null
            ]
        );
    }
    
    // Return success for tracking purposes
    echo json_encode(['success' => true]);
    exit();
}

// If no specific action, return 404
http_response_code(404);
echo json_encode(['error' => 'Endpoint not found']);

?>