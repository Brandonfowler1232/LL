"""
SEC Filing Monitor - Real-time alerts for material corporate filings
Built for SMIF investment edge - monitors 8-K, 10-Q, 10-K, Form 4, DEF 14A
"""

import requests
import json
import time
import logging
from datetime import datetime, timedelta
from pathlib import Path
import hashlib

# Import notification modules
from notifications import send_email, send_discord, send_pushover, send_sms

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('sec_monitor.log'),
        logging.StreamHandler()
    ]
)

class SECMonitor:
    def __init__(self, config_path='config.json'):
        """Initialize SEC monitor with configuration"""
        self.config = self.load_config(config_path)
        self.seen_filings = self.load_seen_filings()
        self.base_url = "https://data.sec.gov/submissions"
        
        # SEC requires User-Agent with contact info
        self.headers = {
            'User-Agent': self.config['sec_user_agent'],
            'Accept-Encoding': 'gzip, deflate',
            'Host': 'data.sec.gov'
        }
        
        logging.info("SEC Monitor initialized")
        logging.info(f"Monitoring {len(self.config['companies'])} companies")
        logging.info(f"Filing types: {', '.join(self.config['filing_types'])}")
    
    def load_config(self, config_path):
        """Load configuration from JSON file"""
        with open(config_path, 'r') as f:
            return json.load(f)
    
    def load_seen_filings(self):
        """Load previously seen filings to avoid duplicates"""
        seen_file = Path('seen_filings.json')
        if seen_file.exists():
            with open(seen_file, 'r') as f:
                return json.load(f)
        return {}
    
    def save_seen_filings(self):
        """Save seen filings to disk"""
        with open('seen_filings.json', 'w') as f:
            json.dump(self.seen_filings, f, indent=2)
    
    def get_filing_hash(self, ticker, accession):
        """Create unique hash for filing"""
        return hashlib.md5(f"{ticker}:{accession}".encode()).hexdigest()
    
    def check_company_filings(self, ticker, cik):
        """Check SEC for new filings from a specific company"""
        try:
            # Pad CIK to 10 digits
            cik_padded = cik.zfill(10)
            url = f"{self.base_url}/CIK{cik_padded}.json"
            
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            recent_filings = data['filings']['recent']
            
            new_filings = []
            
            # Check each recent filing
            for i in range(min(20, len(recent_filings['form']))):  # Check last 20 filings
                form_type = recent_filings['form'][i]
                filing_date = recent_filings['filingDate'][i]
                accession = recent_filings['accessionNumber'][i]
                primary_doc = recent_filings['primaryDocument'][i]
                
                # Create filing hash
                filing_hash = self.get_filing_hash(ticker, accession)
                
                # Check if we've seen this filing before
                if filing_hash in self.seen_filings:
                    continue
                
                # Check if filing type matches our watch list
                if form_type not in self.config['filing_types']:
                    continue
                
                # Check if filing is within our time window (last 24 hours)
                filing_datetime = datetime.strptime(filing_date, '%Y-%m-%d')
                hours_old = (datetime.now() - filing_datetime).total_seconds() / 3600
                
                if hours_old > 24:
                    continue
                
                # Build filing URL
                accession_no_dash = accession.replace('-', '')
                filing_url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession_no_dash}/{primary_doc}"
                
                # This is a new, relevant filing
                filing_info = {
                    'ticker': ticker,
                    'form_type': form_type,
                    'filing_date': filing_date,
                    'accession': accession,
                    'url': filing_url,
                    'hours_old': round(hours_old, 1)
                }
                
                new_filings.append(filing_info)
                
                # Mark as seen
                self.seen_filings[filing_hash] = {
                    'timestamp': datetime.now().isoformat(),
                    'ticker': ticker,
                    'form_type': form_type
                }
                
                logging.info(f"NEW FILING: {ticker} - {form_type} ({hours_old:.1f}h old)")
            
            return new_filings
            
        except requests.exceptions.RequestException as e:
            logging.error(f"Error checking {ticker}: {e}")
            return []
        except Exception as e:
            logging.error(f"Unexpected error for {ticker}: {e}")
            return []
    
    def format_alert_message(self, filing):
        """Format filing info into alert message"""
        message = f"""
🚨 NEW SEC FILING ALERT 🚨

Company: {filing['ticker']}
Form Type: {filing['form_type']}
Filed: {filing['filing_date']} ({filing['hours_old']}h ago)

View Filing:
{filing['url']}

---
SEC Monitor @ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        return message.strip()
    
    def send_notifications(self, filing):
        """Send notifications via configured channels"""
        message = self.format_alert_message(filing)
        subject = f"SEC Alert: {filing['ticker']} - {filing['form_type']}"
        
        notification_methods = self.config.get('notifications', {})
        
        # Email
        if notification_methods.get('email', {}).get('enabled'):
            try:
                send_email(
                    subject=subject,
                    body=message,
                    config=notification_methods['email']
                )
                logging.info(f"Email sent for {filing['ticker']}")
            except Exception as e:
                logging.error(f"Email failed: {e}")
        
        # Discord
        if notification_methods.get('discord', {}).get('enabled'):
            try:
                send_discord(
                    message=message,
                    config=notification_methods['discord']
                )
                logging.info(f"Discord notification sent for {filing['ticker']}")
            except Exception as e:
                logging.error(f"Discord failed: {e}")
        
        # Pushover (mobile push notifications)
        if notification_methods.get('pushover', {}).get('enabled'):
            try:
                send_pushover(
                    title=subject,
                    message=message,
                    config=notification_methods['pushover']
                )
                logging.info(f"Pushover notification sent for {filing['ticker']}")
            except Exception as e:
                logging.error(f"Pushover failed: {e}")
        
        # SMS via Twilio
        if notification_methods.get('sms', {}).get('enabled'):
            try:
                send_sms(
                    message=f"{subject}\n{filing['url']}",
                    config=notification_methods['sms']
                )
                logging.info(f"SMS sent for {filing['ticker']}")
            except Exception as e:
                logging.error(f"SMS failed: {e}")
    
    def run_check_cycle(self):
        """Run one complete check of all companies"""
        logging.info("=" * 60)
        logging.info(f"Starting check cycle at {datetime.now().strftime('%H:%M:%S')}")
        
        total_new_filings = 0
        
        for ticker, cik in self.config['companies'].items():
            # Rate limiting - SEC allows 10 requests/second, we'll do 1/second to be safe
            time.sleep(1)
            
            new_filings = self.check_company_filings(ticker, cik)
            
            for filing in new_filings:
                self.send_notifications(filing)
                total_new_filings += 1
        
        # Save seen filings after each cycle
        self.save_seen_filings()
        
        if total_new_filings > 0:
            logging.info(f"Check cycle complete: {total_new_filings} new filings found")
        else:
            logging.info("Check cycle complete: No new filings")
        
        return total_new_filings
    
    def run_forever(self):
        """Run monitoring loop continuously"""
        logging.info("Starting continuous monitoring...")
        logging.info(f"Check interval: {self.config['check_interval_minutes']} minutes")
        
        cycle_count = 0
        
        try:
            while True:
                cycle_count += 1
                logging.info(f"\nCycle #{cycle_count}")
                
                self.run_check_cycle()
                
                # Wait until next check
                wait_seconds = self.config['check_interval_minutes'] * 60
                logging.info(f"Waiting {self.config['check_interval_minutes']} minutes until next check...")
                time.sleep(wait_seconds)
                
        except KeyboardInterrupt:
            logging.info("\nMonitoring stopped by user")
        except Exception as e:
            logging.error(f"Fatal error in monitoring loop: {e}")
            raise

def main():
    """Main entry point"""
    print("=" * 60)
    print("SEC FILING MONITOR")
    print("Real-time alerts for material corporate filings")
    print("=" * 60)
    print()
    
    monitor = SECMonitor()
    monitor.run_forever()

if __name__ == "__main__":
    main()
