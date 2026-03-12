"""
Notification handlers for SEC filing alerts
Supports: Email (SMTP), Discord (webhook), Pushover (mobile push), SMS (Twilio)
"""

import smtplib
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def send_email(subject, body, config):
    """Send email notification via SMTP"""
    msg = MIMEMultipart()
    msg['From'] = config['from_email']
    msg['To'] = config['to_email']
    msg['Subject'] = subject
    
    msg.attach(MIMEText(body, 'plain'))
    
    # Connect to SMTP server
    if config.get('use_ssl', True):
        server = smtplib.SMTP_SSL(config['smtp_server'], config['smtp_port'])
    else:
        server = smtplib.SMTP(config['smtp_server'], config['smtp_port'])
        server.starttls()
    
    server.login(config['smtp_username'], config['smtp_password'])
    server.send_message(msg)
    server.quit()

def send_discord(message, config):
    """Send notification to Discord via webhook"""
    webhook_url = config['webhook_url']
    
    # Format for Discord
    data = {
        "content": message,
        "username": config.get('bot_name', 'SEC Monitor')
    }
    
    response = requests.post(webhook_url, json=data)
    response.raise_for_status()

def send_pushover(title, message, config):
    """Send mobile push notification via Pushover"""
    url = "https://api.pushover.net/1/messages.json"
    
    data = {
        "token": config['app_token'],
        "user": config['user_key'],
        "title": title,
        "message": message,
        "priority": config.get('priority', 0),  # 0=normal, 1=high, 2=emergency
        "sound": config.get('sound', 'pushover')
    }
    
    response = requests.post(url, data=data)
    response.raise_for_status()

def send_sms(message, config):
    """Send SMS via Twilio"""
    from twilio.rest import Client
    
    client = Client(config['account_sid'], config['auth_token'])
    
    sms = client.messages.create(
        body=message[:1600],  # SMS character limit
        from_=config['from_number'],
        to=config['to_number']
    )
    
    return sms.sid
