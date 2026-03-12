# SEC Monitor - Quick Reference

## Installation (First Time Only)

```bash
pip install -r requirements.txt
```

## Before First Run

1. Edit `config.json`:

   - Update `sec_user_agent` with your real email
   - Enable at least one notification method (email/Discord recommended)
   - Add your credentials for chosen notification method

2. Test setup:

```bash
python test_setup.py
```

## Running the Monitor

### Start monitoring:

```bash
python sec_monitor.py
```

### Run in background (Mac/Linux):

```bash
nohup python sec_monitor.py &
```

### Stop background process:

```bash
pkill -f sec_monitor.py
```

### Check if it's running:

```bash
ps aux | grep sec_monitor
```

## Common Tasks

### View recent alerts:

```bash
tail -f sec_monitor.log
```

### Clear seen filings (start fresh):

```bash
rm seen_filings.json
echo "{}" > seen_filings.json
```

### Add new company:

1. Find CIK: https://www.sec.gov/edgar/search/
2. Edit `config.json` → add to `companies` section:

```json
"TICKER": "CIK_NUMBER"
```

### Change check frequency:

Edit `config.json` → `check_interval_minutes` (min: 5)

## Notification Quick Setup

### Discord (Easiest - 2 minutes):

1. Discord server → Settings → Integrations → Webhooks → New
2. Copy webhook URL
3. `config.json` → discord → `"enabled": true` + paste URL

### Gmail (5 minutes):

1. https://myaccount.google.com/apppasswords
2. Generate app password
3. `config.json` → email → `"enabled": true` + paste password

### Pushover ($5 one-time - best mobile alerts):

1. https://pushover.net/ → Sign up
2. Create app → copy app token
3. Copy user key from dashboard
4. `config.json` → pushover → `"enabled": true` + paste both

## Files Explained

- `sec_monitor.py` - Main monitoring script
- `notifications.py` - Notification handlers
- `config.json` - All your settings (EDIT THIS)
- `requirements.txt` - Python dependencies
- `test_setup.py` - Verify setup works
- `sec_monitor.log` - Log history (auto-created)
- `seen_filings.json` - Tracks alerts sent (auto-created)
- `README.md` - Full documentation

## Troubleshooting

**Not getting alerts?**
→ Check `sec_monitor.log` for errors

**"403 Forbidden" from SEC?**
→ Update `sec_user_agent` with real email

**Email not working?**
→ Use Gmail app password, not regular password

**Want to test notifications?**
→ Lower `check_interval_minutes` to 1 temporarily

## What's Being Monitored

### Filing Types:

- **8-K** - Material events (most important for trading)
- **10-Q** - Quarterly reports
- **10-K** - Annual reports
- **4** - Insider trading
- **DEF 14A** - Proxy statements (shareholder votes)

### Companies (default 20):

Industrials: LMT, RTX, GE, BA, ETN, VRT, CAT, DE, UNP, UAL
Healthcare: LLY, NVO, MRK, ABBV, ISRG, SYK, UNH, HUM, REGN, VRTX

## Pro Tips

1. **Run 24/7 on cloud** (PythonAnywhere free tier)
2. **Use Discord** for instant mobile alerts (free)
3. **Check logs weekly** to tune which filings matter
4. **Add suppliers** to your core companies for early signals
5. **Filter 8-Ks by item** (edit code to only alert on Items 1.01, 2.02, etc.)

## Getting Help

1. Run `python test_setup.py` to diagnose issues
2. Check `sec_monitor.log` for error messages
3. Use Claude Code in VSCode to debug/extend
4. Read full docs in `README.md`

---

**Need to stop it?** `Ctrl+C` or `pkill -f sec_monitor.py`

**Ready to run?** `python sec_monitor.py`
