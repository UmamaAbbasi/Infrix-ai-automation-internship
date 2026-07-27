# utils/alert_system.py
import os
import resend
from dotenv import load_dotenv
from typing import List, Dict
from datetime import datetime

# Load environment variables
load_dotenv()

def send_email_alerts(alerts: List[Dict], recipient_email: str):
    """Send email alerts using Resend API"""
    
    # DEBUG: Print what we received
    print(f"🔍 DEBUG: send_email_alerts called with {len(alerts) if alerts else 0} alerts")
    print(f"🔍 DEBUG: Recipient: {recipient_email}")
    
    if not alerts:
        print("ℹ️ No alerts to send - returning None")
        return None
    
    # Check if API key is set
    api_key = os.getenv('RESEND_API_KEY')
    
    if not api_key:
        print("❌ RESEND_API_KEY not set in .env file")
        return None
    
    # Configure Resend
    resend.api_key = api_key
    
    # FORCE use onboarding@resend.dev for testing
    sender_email = "onboarding@resend.dev"
    from_email = "Competitor War Room <onboarding@resend.dev>"
    
    print(f"ℹ️ Using sender: {from_email}")
    print(f"ℹ️ Sending to: {recipient_email}")
    
    # Prepare email content
    subject = f"🚨 Competitor Alert: {len(alerts)} significant changes detected"
    
    # Build HTML email body
    html_body = f"""
    <h2>📊 Competitor Intelligence Alert</h2>
    <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
    <hr>
    """
    
    for alert in alerts:
        severity_icon = "🔴" if alert.get('severity') == 'HIGH' else "🟡" if alert.get('severity') == 'MEDIUM' else "🟢"
        html_body += f"""
        <p>
            {severity_icon} <strong>[{alert.get('severity', 'LOW')}]</strong> 
            {alert.get('message', 'No details')}
        </p>
        """
    
    html_body += """
    <hr>
    <p style="color: gray; font-size: small;">
        Log in to your dashboard for full analysis.<br>
        <a href="http://localhost:8501">Competitor Intelligence War Room</a>
    </p>
    """
    
    # Send email using Resend
    try:
        params = {
            "from": from_email,
            "to": [recipient_email],
            "subject": subject,
            "html": html_body,
            "tags": [
                {"name": "category", "value": "competitor_alert"},
                {"name": "source", "value": "warroom"}
            ]
        }
        
        print(f"📤 Sending email...")
        email = resend.Emails.send(params)
        print(f"✅ Alert email sent! ID: {email['id']}")
        print(f"📬 Check {recipient_email} inbox and spam folder")
        return email
        
    except Exception as e:
        print(f"❌ Failed to send email: {e}")
        print(f"❌ Error details: {str(e)}")
        return None