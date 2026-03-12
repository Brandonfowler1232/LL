# SEC Filing Monitor - Setup Guide

## What This Does
Monitors 20 companies for SEC filings (8-K, 10-Q, 10-K, Form 4, DEF 14A) and sends you instant alerts via email, Discord, mobile push, or SMS.

## Quick Start (5 Minutes)

### 1. Install Python Dependencies
```bash
cd sec_monitor
pip install -r requirements.txt
```

### 2. Configure Your Settings
Edit `config.json`:

**REQUIRED - Update SEC User Agent:**
```json
"sec_user_agent": "YourName your.actual.email@example.com"
```
⚠️ SEC requires this - use your real email or they'll block you

**REQUIRED - Enable at least one notification method** (see Notification Setup below)

### 3. Run the Monitor
```bash
python sec_monitor.py
```

That's it! The script will:
- Check all 20 companies every 5 minutes
- Alert you immediately when new filings appear
- Log everything to `sec_monitor.log`
- Track seen filings in `seen_filings.json` (prevents duplicates)

---

## Notification Setup

### Option 1: Email (Gmail - Easiest)

1. **Enable Gmail App Password:**
   - Go to: https://myaccount.google.com/apppasswords
   - Generate app password for "Mail"
   - Copy the 16-character password

2. **Update config.json:**
```json
"email": {
  "enabled": true,
  "smtp_server": "smtp.gmail.com",
  "smtp_port": 465,
  "smtp_username": "your.email@gmail.com",
  "smtp_password": "your_16_char_app_password",
  "from_email": "your.email@gmail.com",
  "to_email": "your.email@gmail.com"
}
```

### Option 2: Discord (Free, Recommended)

1. **Create Discord Webhook:**
   - Open Discord server
   - Server Settings → Integrations → Webhooks → New Webhook
   - Copy webhook URL

2. **Update config.json:**
```json
"discord": {
  "enabled": true,
  "webhook_url": "https://discord.com/api/webhooks/YOUR_WEBHOOK_HERE",
  "bot_name": "SEC Filing Bot"
}
```

### Option 3: Pushover (Mobile Push - $5 one-time)

Best for instant phone notifications without SMS costs.

1. **Sign up:** https://pushover.net/
2. **Get credentials:**
   - App Token: Create new app → copy token
   - User Key: Your account page
3. **Update config.json:**
```json
"pushover": {
  "enabled": true,
  "app_token": "YOUR_APP_TOKEN",
  "user_key": "YOUR_USER_KEY",
  "priority": 1,
  "sound": "pushover"
}
```

### Option 4: SMS (Twilio - Costs ~$1/month)

1. **Sign up:** https://www.twilio.com/try-twilio
2. **Get phone number** (free trial includes one)
3. **Get credentials:** Dashboard → Account SID & Auth Token
4. **Update config.json:**
```json
"sms": {
  "enabled": true,
  "account_sid": "YOUR_ACCOUNT_SID",
  "auth_token": "YOUR_AUTH_TOKEN",
  "from_number": "+1234567890",
  "to_number": "+1234567890"
}
```

---

## Customizing Your Watchlist

### Add/Remove Companies
Edit `config.json` → `companies` section:

```json
"companies": {
  "AAPL": "0000320193",
  "MSFT": "0000789019"
}
```

**How to find CIK numbers:**
1. Go to: https://www.sec.gov/edgar/search/
2. Search company name
3. CIK is in the URL: `CIK=0000123456`

### Change Filing Types
Edit `filing_types` in config.json:
- `"8-K"` - Material events (most important)
- `"10-Q"` - Quarterly reports
- `"10-K"` - Annual reports
- `"4"` - Insider trading
- `"DEF 14A"` - Proxy statements
- `"13F-HR"` - Institutional holdings (quarterly)

### Adjust Check Frequency
Edit `check_interval_minutes` (default: 5)
- Minimum: 5 minutes (don't go lower - respect SEC rate limits)
- Maximum: Whatever you want (60 = once per hour)

---

## Running 24/7

### Option A: Your Computer

**Mac/Linux:**
```bash
# Run in background
nohup python sec_monitor.py &

# Check it's running
ps aux | grep sec_monitor

# Stop it
pkill -f sec_monitor.py
```

**Windows:**
```powershell
# Run in background (PowerShell)
Start-Process python -ArgumentList "sec_monitor.py" -WindowStyle Hidden

# Or just keep terminal open
```

### Option B: Cloud (Free - PythonAnywhere)

1. **Sign up:** https://www.pythonanywhere.com/ (free tier)
2. **Upload files:**
   - Dashboard → Files → Upload all files
3. **Install requirements:**
   - Dashboard → Consoles → Bash
   - `pip install -r requirements.txt`
4. **Create scheduled task:**
   - Dashboard → Tasks
   - Command: `python /home/yourusername/sec_monitor.py`
   - Run once, it will loop forever

### Option C: Raspberry Pi ($35 one-time)

Perfect for 24/7 monitoring at home:
1. Install Raspberry Pi OS
2. Copy files to Pi
3. Run: `python sec_monitor.py`
4. Set to auto-start on boot

---

## Understanding the Output

### Console Output:
```
2026-03-03 14:23:15 - INFO - Starting check cycle at 14:23:15
2026-03-03 14:23:17 - INFO - NEW FILING: LMT - 8-K (2.3h old)
2026-03-03 14:23:17 - INFO - Email sent for LMT
2026-03-03 14:23:45 - INFO - Check cycle complete: 1 new filings found
```

### Alert Format:
```
🚨 NEW SEC FILING ALERT 🚨

Company: LMT
Form Type: 8-K
Filed: 2026-03-03 (2.3h ago)

View Filing:
https://www.sec.gov/Archives/edgar/data/936468/...

---
SEC Monitor @ 2026-03-03 14:23:17
```

### Files Created:
- `sec_monitor.log` - Full log history
- `seen_filings.json` - Tracks what you've been alerted about (prevents duplicates)

---

## Troubleshooting

### "403 Forbidden" from SEC
**Problem:** SEC blocked you  
**Fix:** Update `sec_user_agent` in config.json with your real email

### "No module named 'requests'"
**Problem:** Dependencies not installed  
**Fix:** `pip install -r requirements.txt`

### Email not sending (Gmail)
**Problem:** Wrong password or 2FA  
**Fix:** Use app password (not your regular Gmail password)

### "Rate limit exceeded"
**Problem:** Checking too frequently  
**Fix:** Increase `check_interval_minutes` to 5 or higher

### Not receiving alerts
**Problem:** Notification config incorrect  
**Check:**
1. Is `enabled: true` for your notification method?
2. Are credentials correct?
3. Check `sec_monitor.log` for errors

---

## Advanced Usage

### Filter by 8-K Item Numbers
Edit `sec_monitor.py` and add item filtering:
```python
# Only alert on material 8-K items
material_items = ['1.01', '2.02', '5.02', '8.01']  # Acquisitions, earnings, CEO change, major events
```

### Track Supplier Chains
Add supplier CIKs to watchlist, then search their 8-Ks for mentions of parent companies.

### Analyze Filing Content
The script could be extended to:
- Download filing text
- Search for keywords ("acquisition", "guidance", "CEO")
- Sentiment analysis on MD&A sections

**Use Claude Code in VSCode to add these features!**

---

## Legal & Ethics

✅ **Legal:** SEC explicitly allows automated access to EDGAR  
✅ **Rate limits respected:** 1 request/second (SEC allows 10/sec)  
✅ **Public data only:** All filings are public information  

⚠️ **Trading:** This tool provides information edge, but:
- Don't trade on material non-public info
- Check your school's trading policies
- SMIF may have specific rules

---

## Support

**Common questions:**
1. **"Can I add more companies?"** Yes, edit config.json
2. **"Can I check more frequently?"** No, 5 min minimum (SEC rate limits)
3. **"Does this work for international filings?"** No, SEC only (US companies)
4. **"Can I filter by company size?"** Yes, just remove small-caps from watchlist

**Need help?** 
- Check `sec_monitor.log` for error messages
- Use Claude Code in VSCode to debug/extend
- Test with `python sec_monitor.py` (will show errors immediately)

---

## What's Next?

**Extend this system with Claude Code:**
1. Add Form 13F tracking (institutional buying/selling)
2. Parse 8-K Item numbers (only alert on material items)
3. Download and analyze filing text
4. Build dashboard showing filing frequency trends
5. Add machine learning for filing sentiment analysis

**The edge is in the details you add.**
