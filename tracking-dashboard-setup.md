# SEO Performance Tracking Dashboard Setup

## Dashboard Architecture Overview

### Key Performance Indicators (KPIs)

#### Primary Metrics
1. **Organic Traffic Growth**
   - Monthly unique visitors from organic search
   - Year-over-year growth rate
   - Traffic by device type (desktop/mobile/tablet)

2. **Keyword Rankings**
   - Total keywords ranking in top 100
   - Keywords in top 20 positions
   - Average keyword position
   - Featured snippet appearances

3. **Content Performance**
   - Page views per piece of content
   - Time on page by content type
   - Bounce rate by topic category
   - Social shares per article

4. **Business Impact**
   - Affiliate clicks generated
   - Conversion rate by content category
   - Revenue per article
   - ROI on content creation

#### Secondary Metrics
1. **Technical SEO Health**
   - Page load speed
   - Core Web Vitals scores
   - Crawl error count
   - Index coverage status

2. **Competitive Position**
   - Market share of keywords
   - Visibility score vs competitors
   - Content gap opportunities identified
   - Backlink acquisition rate

## Google Data Studio Dashboard Template

### Dashboard Layout Structure

```
Page 1: Executive Summary
├── Traffic Overview (Last 30/60/90 days)
├── Revenue Performance
├── Content Pipeline Status
└── Key Goal Progress

Page 2: Keyword Performance
├── Rankings Overview
├── Position Distribution
├── SERP Feature Tracking
└── Competitor Comparison

Page 3: Content Analytics
├── Top Performing Articles
├── Content Type Performance
├── Topic Category Breakdown
└── Content ROI Analysis

Page 4: Business Impact
├── Affiliate Revenue Tracking
├── Conversion Funnel
├── Tool-Specific Performance
└── Revenue Attribution
```

### Data Sources Integration

#### Google Analytics 4 Configuration
```sql
-- Custom Dimensions to Track
1. content_category (AI writing, AI video, AI image, etc.)
2. content_type (review, comparison, tutorial, guide)
3. keyword_intent (commercial, informational, transactional)
4. affiliate_click (yes/no)
5. target_audience (beginner, intermediate, advanced)
```

#### Google Search Console Setup
```sql
-- Performance Metrics to Export
1. Clicks by query and page
2. Impressions by device
3. CTR by position
4. Average position trends
5. AMP vs non-AMP performance
```

#### SEMRush Data Integration
```json
{
  "metrics": [
    "keyword_rankings",
    "market_trends", 
    "competitor_positions",
    "backlink_growth",
    "content_performance"
  ],
  "frequency": "weekly",
  "export_format": "csv"
}
```

#### Ahrefs Integration
```json
{
  "tracking_data": [
    "organic_traffic",
    "keyword_rankings", 
    "backlink_profile",
    "content_gap_analysis",
    "competitor_analysis"
  ],
  "update_frequency": "daily"
}
```

## Custom Tracking Scripts

### Google Tag Manager Setup

#### Affiliate Link Tracking
```javascript
// GTM Custom HTML Tag for Affiliate Link Tracking
<script>
(function() {
  // Track affiliate link clicks
  document.addEventListener('click', function(e) {
    const target = e.target.closest('a');
    if (target && target.href.includes('affiliate-partner')) {
      dataLayer.push({
        'event': 'affiliate_click',
        'affiliate_tool': target.dataset.toolName,
        'content_category': target.dataset.category,
        'page_location': window.location.href
      });
    }
  });
})();
</script>
```

#### Content Engagement Tracking
```javascript
// Scroll depth tracking for long-form content
function trackScrollDepth() {
  const milestones = [25, 50, 75, 90];
  let maxDepth = 0;
  
  window.addEventListener('scroll', () => {
    const scrollPercent = Math.round(
      (window.scrollY / (document.body.scrollHeight - window.innerHeight)) * 100
    );
    
    milestones.forEach(milestone => {
      if (scrollPercent >= milestone && maxDepth < milestone) {
        maxDepth = milestone;
        dataLayer.push({
          'event': 'content_engagement',
          'engagement_type': 'scroll_depth',
          'depth_percent': milestone,
          'page_title': document.title
        });
      }
    });
  });
}
```

### WordPress Analytics Plugin Configuration

#### Essential Plugins
1. **MonsterInsights Pro** - Enhanced GA4 integration
2. **Rank Math Pro** - SEO tracking and schema
3. **ThirstyAffiliates** - Affiliate link management
4. **WP Rocket** - Performance optimization tracking

#### Custom Event Tracking
```php
// WordPress functions.php additions
function track_content_performance($post_id) {
    if ('post' === get_post_type($post_id)) {
        $categories = wp_get_post_categories($post_id);
        $primary_category = $categories[0] ?? 'uncategorized';
        
        // Custom dimension data layer push
        echo "<script>
        dataLayer.push({
            'content_category': '{$primary_category}',
            'content_type': '" . get_post_meta($post_id, '_content_type', true) . "',
            'target_audience': '" . get_post_meta($post_id, '_target_audience', true) . "'
        });
        </script>";
    }
}
add_action('wp_head', 'track_content_performance');
```

## Automated Reporting System

### Weekly Performance Report Template

#### Report Structure
```
Weekly SEO Performance Report - [Date Range]

1. Executive Summary
   ├── Key Highlights
   ├── Traffic Growth
   ├── Revenue Impact
   └── Action Items

2. Traffic Analysis
   ├── Organic Traffic Overview
   ├── New vs Returning Visitors
   ├── Traffic by Content Category
   └── Top Performing Pages

3. Keyword Rankings
   ├── Rankings Movement
   ├── New Rankings
   ├── Lost Rankings
   └── SERP Feature Changes

4. Content Performance
   ├── Published Content This Week
   ├── Content Engagement Metrics
   ├── Social Sharing Performance
   └── Content ROI Analysis

5. Competitive Analysis
   ├── Market Share Changes
   ├── Competitor Movements
   ├── New Opportunities
   └── Threat Assessment
```

#### Automated Email Report Script
```python
#!/usr/bin/env python3
"""
Automated SEO Performance Report Generator
Sends weekly performance reports via email
"""

import smtplib
import pandas as pd
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime, timedelta
import gspread  # Google Sheets API
import requests  # Google Analytics API

class SEOReportGenerator:
    def __init__(self, config):
        self.config = config
        self.ga_api_key = config['ga_api_key']
        self.view_id = config['ga_view_id']
        self.email_recipients = config['email_recipients']
        
    def get_google_analytics_data(self, start_date, end_date):
        """Fetch traffic data from Google Analytics"""
        url = f"https://www.googleapis.com/analytics/v3/data/ga"
        params = {
            'ids': f'ga:{self.view_id}',
            'start-date': start_date,
            'end-date': end_date,
            'metrics': 'ga:users,ga:sessions,ga:pageviews,ga:bounceRate',
            'dimensions': 'ga:pagePath,ga:deviceCategory',
            'access_token': self.ga_api_key
        }
        
        response = requests.get(url, params=params)
        return response.json()
    
    def get_semrush_data(self, domain):
        """Fetch keyword ranking data from SEMRush"""
        # API call to SEMRush
        pass
    
    def generate_report_html(self, data):
        """Generate HTML report template"""
        html_template = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Weekly SEO Performance Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; }}
                .metric {{ margin: 20px 0; padding: 15px; background: #f5f5f5; }}
                .positive {{ color: green; }}
                .negative {{ color: red; }}
            </style>
        </head>
        <body>
            <h1>SEO Performance Report - {datetime.now().strftime('%Y-%m-%d')}</h1>
            
            <div class="metric">
                <h3>Organic Traffic</h3>
                <p>Total Sessions: {data.get('total_sessions', 'N/A')}</p>
                <p>Change from Last Week: <span class="{data.get('traffic_change_class', '')}">{data.get('traffic_change', 'N/A')}%</span></p>
            </div>
            
            <div class="metric">
                <h3>Keyword Rankings</h3>
                <p>Total Keywords Ranking: {data.get('total_keywords', 'N/A')}</p>
                <p>Top 20 Rankings: {data.get('top_20_rankings', 'N/A')}</p>
            </div>
            
            <div class="metric">
                <h3>Content Performance</h3>
                <p>Articles Published: {data.get('articles_published', 'N/A')}</p>
                <p>Avg Time on Page: {data.get('avg_time_on_page', 'N/A')}s</p>
            </div>
            
            <div class="metric">
                <h3>Revenue Impact</h3>
                <p>Affiliate Clicks: {data.get('affiliate_clicks', 'N/A')}</p>
                <p>Conversion Rate: {data.get('conversion_rate', 'N/A')}%</p>
            </div>
        </body>
        </html>
        """
        return html_template
    
    def send_email_report(self, html_content):
        """Send report via email"""
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"Weekly SEO Performance Report - {datetime.now().strftime('%Y-%m-%d')}"
        msg['From'] = self.config['sender_email']
        msg['To'] = ', '.join(self.email_recipients)
        
        msg.attach(MIMEText(html_content, 'html'))
        
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.starttls()
            server.login(self.config['sender_email'], self.config['sender_password'])
            server.send_message(msg)
    
    def generate_weekly_report(self):
        """Main report generation function"""
        end_date = datetime.now() - timedelta(days=1)
        start_date = end_date - timedelta(days=7)
        
        # Fetch data from various sources
        ga_data = self.get_google_analytics_data(
            start_date.strftime('%Y-%m-%d'),
            end_date.strftime('%Y-%m-%d')
        )
        
        semrush_data = self.get_semrush_data(self.config['domain'])
        
        # Compile report data
        report_data = {
            'total_sessions': ga_data.get('totalsForAllResults', {}).get('ga:sessions', 0),
            'traffic_change': '+15%',  # Calculate based on previous week
            'traffic_change_class': 'positive',
            'total_keywords': semrush_data.get('keyword_count', 0),
            'top_20_rankings': semrush_data.get('top_20_count', 0),
            'articles_published': 4,  # Track from content calendar
            'avg_time_on_page': 245,  # From GA
            'affiliate_clicks': 156,  # From GTM tracking
            'conversion_rate': 3.2  # Calculate from affiliate platform
        }
        
        # Generate and send report
        html_report = self.generate_report_html(report_data)
        self.send_email_report(html_report)
        
        print(f"Weekly report sent to {len(self.email_recipients)} recipients")

# Configuration (move to secure config file)
config = {
    'ga_api_key': 'your_ga_api_key',
    'ga_view_id': 'your_ga_view_id',
    'domain': 'yourwebsite.com',
    'sender_email': 'reports@yourwebsite.com',
    'sender_password': 'your_email_password',
    'email_recipients': [
        'team@yourwebsite.com',
        'manager@yourwebsite.com'
    ]
}

# Run weekly report
if __name__ == "__main__":
    reporter = SEOReportGenerator(config)
    reporter.generate_weekly_report()
```

## Alert System Setup

### Performance Alerts Configuration

#### Google Analytics Alerts
```json
{
  "alerts": [
    {
      "name": "Traffic Drop Alert",
      "condition": "sessions < previous_week * 0.8",
      "frequency": "daily",
      "recipients": ["seo-team@company.com"]
    },
    {
      "name": "Conversion Rate Drop",
      "condition": "conversion_rate < 2.0",
      "frequency": "weekly",
      "recipients": ["marketing@company.com"]
    },
    {
      "name": "New Keyword Ranking",
      "condition": "new_keyword_position <= 20",
      "frequency": "daily",
      "recipients": ["content-team@company.com"]
    }
  ]
}
```

#### Slack Bot Integration
```python
import slack_sdk

class SEOSlackBot:
    def __init__(self, token):
        self.client = slack_sdk.WebClient(token=token)
        self.channel = "#seo-alerts"
    
    def send_alert(self, message, alert_type="info"):
        """Send SEO alert to Slack"""
        color_map = {
            "info": "#36a64f",
            "warning": "#ff9500", 
            "error": "#ff0000"
        }
        
        self.client.chat_postMessage(
            channel=self.channel,
            blocks=[{
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*SEO Alert: {alert_type.upper()}*\n{message}"
                }
            }],
            color=color_map.get(alert_type, "#36a64f")
        )
    
    def notify_keyword_ranking(self, keyword, position, previous_position):
        """Notify about keyword ranking improvement"""
        message = f"🎯 Keyword Ranking Update\n*{keyword}*\nPrevious: {previous_position}\nCurrent: {position}"
        self.send_alert(message, "info")
    
    def notify_traffic_spike(self, traffic_increase, source):
        """Notify about unusual traffic spike"""
        message = f"📈 Traffic Spike Detected\n{traffic_increase}% increase from {source}"
        self.send_alert(message, "warning")
```

## Monthly Review Process

### Monthly SEO Review Checklist

#### Technical Review
- [ ] Page speed audit (GTmetrix/Pagespeed Insights)
- [ ] Core Web Vitals assessment
- [ ] Crawl error review (Google Search Console)
- [ ] Index coverage status check
- [ ] Schema markup validation
- [ ] Internal link audit

#### Content Review
- [ ] Content performance analysis
- [ ] Keyword ranking movement review
- [ ] Content gap identification
- [ ] Competitor content analysis
- [ ] SERP feature optimization review
- [ ] Content update schedule assessment

#### Business Impact Review
- [ ] Revenue attribution analysis
- [ ] Affiliate program performance
- [ ] Conversion funnel optimization
- [ ] ROI per content category
- [ ] Customer acquisition cost analysis
- [ ] Market share growth assessment

#### Strategy Review
- [ ] Goal achievement progress
- [ ] Competitive position analysis
- [ ] Market trend impact assessment
- [ ] Resource allocation review
- [ ] Next month's strategy adjustment
- [ ] Quarterly goal alignment

This comprehensive tracking setup provides the foundation for measuring SEO success, identifying optimization opportunities, and demonstrating business impact from AI tools affiliate content.