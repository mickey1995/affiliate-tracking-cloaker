// Email Automation Scripts for AI Flow Business

// Gmail Apps Script for Business Email Processing
function setupBusinessEmailAutomation() {
  // Create labels if they don't exist
  const labels = ['Business', 'Affiliate Inquiries', 'Urgent', 'Archived'];
  labels.forEach(label => {
    if (!GmailApp.getUserLabelByName(label)) {
      GmailApp.createLabel(label);
    }
  });
}

// Process incoming business emails
function processBusinessEmails() {
  const threads = GmailApp.search('to:business@aiflow.to is:unread');
  
  threads.forEach(function(thread) {
    const subject = thread.getFirstMessageSubject().toLowerCase();
    const from = thread.getMessages()[0].getFrom();
    
    // Add business label
    const businessLabel = GmailApp.getUserLabelByName('Business');
    thread.addLabel(businessLabel);
    
    // Categorize based on content
    if (subject.includes('urgent') || subject.includes('asap')) {
      const urgentLabel = GmailApp.getUserLabelByName('Urgent');
      thread.addLabel(urgentLabel);
    }
    
    if (subject.includes('affiliate') || subject.includes('partner')) {
      const affiliateLabel = GmailApp.getUserLabelByName('Affiliate Inquiries');
      thread.addLabel(affiliateLabel);
      
      // Send auto-response
      if (!thread.hasStarredMessages()) {
        thread.reply('', {
          htmlBody: getAffiliateResponse(),
          name: 'AI Flow Business Team'
        });
        thread.markStarred();
      }
    }
    
    // Mark as read after processing
    thread.markRead();
  });
}

// Affiliate inquiry auto-response template
function getAffiliateResponse() {
  return `
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
      <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; text-align: center; color: white; border-radius: 10px 10px 0 0;">
        <h1 style="margin: 0; font-size: 28px;">AI Flow Affiliate Program</h1>
        <p style="margin: 10px 0 0; opacity: 0.9;">Thank you for your interest!</p>
      </div>
      
      <div style="background: #f8f9fa; padding: 30px; border-radius: 0 0 10px 10px; border: 1px solid #e9ecef;">
        <p>Dear Partner,</p>
        <p>Thank you for your interest in the AI Flow affiliate program. We're excited about the possibility of working together!</p>
        
        <h3 style="color: #495057; margin-top: 25px;">What We Offer:</h3>
        <ul style="line-height: 1.8; color: #6c757d;">
          <li><strong>Competitive Commission Rates:</strong> Up to 30% recurring commissions</li>
          <li><strong>Real-time Dashboard:</strong> Track clicks, conversions, and earnings</li>
          <li><strong>Marketing Materials:</strong> Banners, email templates, and landing pages</li>
          <li><strong>Monthly Payouts:</strong> Reliable payments via PayPal or wire transfer</li>
          <li><strong>Dedicated Support:</strong> Personal affiliate manager for top performers</li>
        </ul>
        
        <div style="background: white; padding: 20px; border-radius: 8px; margin: 25px 0; border-left: 4px solid #667eea;">
          <h4 style="margin-top: 0; color: #495057;">Next Steps:</h4>
          <ol style="line-height: 1.8; color: #6c757d;">
            <li>Sign up at our <a href="https://aiflow.to/affiliate" style="color: #667eea;">affiliate portal</a></li>
            <li>Complete your profile and payment information</li>
            <li>Access marketing materials in your dashboard</li>
            <li>Start promoting and earning commissions!</li>
          </ol>
        </div>
        
        <p>Have questions? Simply reply to this email, and our affiliate team will get back to you within 24 hours.</p>
        
        <div style="text-align: center; margin-top: 30px;">
          <a href="https://aiflow.to/affiliate" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 12px 30px; text-decoration: none; border-radius: 25px; display: inline-block; font-weight: bold;">Join Our Affiliate Program</a>
        </div>
        
        <hr style="border: none; border-top: 1px solid #e9ecef; margin: 30px 0;">
        
        <div style="text-align: center; color: #6c757d; font-size: 12px;">
          <p><strong>Best regards,</strong><br>
          AI Flow Affiliate Team<br>
          <a href="mailto:business@aiflow.to">business@aiflow.to</a><br>
          <a href="https://www.aiflow.to">www.aiflow.to</a></p>
        </div>
      </div>
    </div>
  `;
}

// Weekly digest function
function sendWeeklyBusinessDigest() {
  const lastWeek = new Date();
  lastWeek.setDate(lastWeek.getDate() - 7);
  
  const threads = GmailApp.search('to:business@aiflow.to after:' + lastWeek.getTime() / 1000);
  const stats = {
    total: threads.length,
    affiliate: 0,
    urgent: 0,
    other: 0
  };
  
  threads.forEach(function(thread) {
    const subject = thread.getFirstMessageSubject().toLowerCase();
    if (subject.includes('affiliate')) stats.affiliate++;
    else if (subject.includes('urgent')) stats.urgent++;
    else stats.other++;
  });
  
  const digestHtml = `
    <h2>Weekly Business Email Digest</h2>
    <p><strong>Period:</strong> ${lastWeek.toDateString()} - ${new Date().toDateString()}</p>
    <ul>
      <li>Total emails: ${stats.total}</li>
      <li>Affiliate inquiries: ${stats.affiliate}</li>
      <li>Urgent emails: ${stats.urgent}</li>
      <li>Other business emails: ${stats.other}</li>
    </ul>
  `;
  
  GmailApp.createDraft('me', 'Weekly Business Digest - AI Flow', '', {
    htmlBody: digestHtml
  });
}

// Setup trigger for automatic processing
function createAutomationTrigger() {
  // Run every 15 minutes during business hours
  ScriptApp.newTrigger('processBusinessEmails')
    .timeBased()
    .everyMinutes(15)
    .create();
    
  // Weekly digest on Fridays at 4 PM
  ScriptApp.newTrigger('sendWeeklyBusinessDigest')
    .timeBased()
    .onWeekDay(ScriptApp.WeekDay.FRIDAY)
    .atHour(16)
    .create();
}

// Zapier Webhook Handler (if using external automation)
function handleZapierWebhook(e) {
  const data = JSON.parse(e.postData.contents);
  
  switch (data.event) {
    case 'new_affiliate_inquiry':
      logAffiliateInquiry(data);
      break;
    case 'urgent_email':
      notifyTeam(data);
      break;
    default:
      console.log('Unknown event type:', data.event);
  }
}

// Log affiliate inquiries to Google Sheets
function logAffiliateInquiry(data) {
  const sheet = SpreadsheetApp.openById('your-spreadsheet-id').getSheetByName('Affiliate Inquiries');
  const row = [
    new Date(),
    data.from,
    data.subject,
    data.snippet,
    'Awaiting response'
  ];
  sheet.appendRow(row);
}

// Send notifications for urgent emails
function notifyTeam(data) {
  const message = `Urgent email received:\nFrom: ${data.from}\nSubject: ${data.subject}\n\nPlease check business@aiflow.to immediately.`;
  
  // You can integrate with Slack, Teams, or SMS here
  // Example: Slack webhook
  UrlFetchApp.fetch('your-slack-webhook-url', {
    method: 'POST',
    contentType: 'application/json',
    payload: JSON.stringify({
      text: message,
      channel: '#business-alerts'
    })
  });
}

// Test function to verify setup
function testAutomation() {
  const testThread = GmailApp.search('to:business@aiflow.to')[0];
  if (testThread) {
    console.log('Found test thread:', testThread.getFirstMessageSubject());
    processBusinessEmails();
    console.log('Automation test completed successfully');
  } else {
    console.log('No test threads found. Please send a test email first.');
  }
}