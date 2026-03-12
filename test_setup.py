"""
Test script to verify SEC Monitor setup
Run this before starting the main monitor
"""

import json
import requests
from pathlib import Path

def test_config():
    """Test configuration file"""
    print("=" * 60)
    print("SEC MONITOR - SETUP TEST")
    print("=" * 60)
    print()
    
    # Check if config exists
    if not Path('config.json').exists():
        print("❌ config.json not found!")
        return False
    
    print("✓ config.json found")
    
    # Load and validate config
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
        print("✓ config.json is valid JSON")
    except json.JSONDecodeError as e:
        print(f"❌ config.json has JSON errors: {e}")
        return False
    
    # Check user agent
    user_agent = config.get('sec_user_agent', '')
    if 'example.com' in user_agent or '@' not in user_agent:
        print("⚠️  WARNING: Update sec_user_agent with your real email!")
        print(f"   Current: {user_agent}")
    else:
        print(f"✓ User agent configured: {user_agent}")
    
    # Check companies
    companies = config.get('companies', {})
    print(f"✓ Monitoring {len(companies)} companies")
    
    # Check filing types
    filing_types = config.get('filing_types', [])
    print(f"✓ Tracking {len(filing_types)} filing types: {', '.join(filing_types)}")
    
    # Check notifications
    notifications = config.get('notifications', {})
    enabled_methods = [k for k, v in notifications.items() if v.get('enabled')]
    
    if not enabled_methods:
        print("⚠️  WARNING: No notification methods enabled!")
        print("   Edit config.json and enable at least one notification method")
    else:
        print(f"✓ Notifications enabled: {', '.join(enabled_methods)}")
    
    return True

def test_sec_connection():
    """Test connection to SEC API"""
    print()
    print("Testing SEC API connection...")
    
    try:
        # Test with Apple (well-known CIK)
        url = "https://data.sec.gov/submissions/CIK0000320193.json"
        headers = {
            'User-Agent': 'Test test@example.com'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            print("✓ SEC API connection successful")
            data = response.json()
            print(f"✓ Retrieved data for: {data['name']}")
            return True
        elif response.status_code == 403:
            print("❌ SEC blocked the request (403 Forbidden)")
            print("   This usually means invalid User-Agent")
            print("   Update sec_user_agent in config.json with your real email")
            return False
        else:
            print(f"❌ SEC API returned status code: {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        return False

def test_notifications():
    """Test notification setup"""
    print()
    print("Checking notification configuration...")
    
    with open('config.json', 'r') as f:
        config = json.load(f)
    
    notifications = config.get('notifications', {})
    
    # Email
    if notifications.get('email', {}).get('enabled'):
        email_cfg = notifications['email']
        if 'your.email@gmail.com' in email_cfg.get('smtp_username', ''):
            print("⚠️  Email: Update credentials in config.json")
        else:
            print("✓ Email configured")
    
    # Discord
    if notifications.get('discord', {}).get('enabled'):
        webhook = notifications['discord'].get('webhook_url', '')
        if 'YOUR_WEBHOOK' in webhook:
            print("⚠️  Discord: Update webhook URL in config.json")
        else:
            print("✓ Discord configured")
    
    # Pushover
    if notifications.get('pushover', {}).get('enabled'):
        token = notifications['pushover'].get('app_token', '')
        if 'YOUR_APP_TOKEN' in token:
            print("⚠️  Pushover: Update credentials in config.json")
        else:
            print("✓ Pushover configured")
    
    # SMS
    if notifications.get('sms', {}).get('enabled'):
        sid = notifications['sms'].get('account_sid', '')
        if 'YOUR_TWILIO' in sid:
            print("⚠️  SMS: Update Twilio credentials in config.json")
        else:
            print("✓ SMS configured")

def main():
    config_ok = test_config()
    
    if config_ok:
        sec_ok = test_sec_connection()
        test_notifications()
        
        print()
        print("=" * 60)
        if sec_ok:
            print("✓ SETUP TEST PASSED")
            print()
            print("You're ready to run: python sec_monitor.py")
        else:
            print("⚠️  SETUP TEST COMPLETED WITH WARNINGS")
            print()
            print("Fix the issues above, then run: python test_setup.py")
        print("=" * 60)
    else:
        print()
        print("=" * 60)
        print("❌ SETUP TEST FAILED")
        print("Fix the errors above and try again")
        print("=" * 60)

if __name__ == "__main__":
    main()
