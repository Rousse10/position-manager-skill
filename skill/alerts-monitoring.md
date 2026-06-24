# Alerts & Monitoring

> **Setting up automated alerts for CLMM position monitoring.**
> Out-of-range detection, IL thresholds, fee accumulation tracking.

---

## Alert Types

| Alert | Trigger | Severity | Delivery |
|-------|---------|----------|----------|
| **Out-of-range** | Position exits active range | 🔴 High | Immediate |
| **Near edge** | Price within X% of range boundary | 🟡 Medium | Once per hour |
| **IL threshold** | IL exceeds configured % | 🟡 Medium | Immediate |
| **High fees** | Fees accumulated > threshold | 🟢 Low | Daily digest |
| **Rebalance needed** | Combined IL + fee analysis | 🟡 Medium | Once per shift |

---

## Threshold Configuration

```json
{
  "alert_thresholds": {
    "range_edge_percent": 10,
    "il_threshold_percent": 5.0,
    "fee_accumulation_usd": 50,
    "rebalance_il_fee_ratio": 2.0
  },
  "check_interval_minutes": 30,
  "notification": "console"
}
```

### Threshold Guide

| Setting | Default | Conservative | Aggressive |
|---------|---------|-------------|------------|
| `range_edge_percent` | 10% | 15% | 5% |
| `il_threshold_percent` | 5.0% | 3.0% | 8.0% |
| `fee_accumulation_usd` | $50 | $20 | $100 |
| `rebalance_il_fee_ratio` | 2.0× | 1.5× | 3.0× |

---

## Monitoring Setup

### Option 1: Cron-based monitoring (recommended)

```bash
# Every 30 minutes: check all tracked positions
*/30 * * * * cd /path/to/position-manager-skill && python3 scripts/rebalance-check.py --alert 2>&1 | tee -a logs/monitor.log

# Daily digest: full portfolio report
0 8 * * * cd /path/to/position-manager-skill && python3 scripts/track-positions.py --report 2>&1
```

### Option 2: Continuous monitoring (real-time)

```bash
# Watch mode — polls every 60 seconds
python3 scripts/track-positions.py --watch --interval 60
```

---

## Alert Output Format

```json
{
  "timestamp": "2026-06-24T14:30:00Z",
  "type": "OUT_OF_RANGE",
  "severity": "HIGH",
  "position": {
    "protocol": "Orca",
    "pool": "SOL/USDC",
    "address": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
    "range": "$125.00 - $175.00",
    "current_price": "$180.25"
  },
  "message": "⛔ Orca SOL/USDC position went out-of-range!\n  Current: $180.25 (above $175.00 upper bound)\n  Position is 100% in SOL — no fees accruing.\n  Recommend: rebalance to new range.",
  "action": "REBALANCE_RECOMMENDED"
}
```

---

## Webhook Integration (Optional)

```python
import requests

def send_discord_alert(message, webhook_url):
    requests.post(webhook_url, json={"content": message})

def send_telegram_alert(message, bot_token, chat_id):
    requests.post(
        f"https://api.telegram.org/bot{bot_token}/sendMessage",
        json={"chat_id": chat_id, "text": message}
    )
```

---

## Related

- `scripts/track-positions.py` — Monitoring implementation
- `scripts/rebalance-check.py` — Alert evaluation
