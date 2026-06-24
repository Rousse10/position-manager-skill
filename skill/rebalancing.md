# Rebalancing Strategies

> **When and how to rebalance your CLMM positions across Orca, Raydium, and Meteora.**
> Decision framework, strategy selection, and cost analysis.

---

## When to Rebalance

### Decision Matrix

| Condition | Action | Urgency |
|-----------|--------|---------|
| Position is **out-of-range** | Rebalance immediately | 🔴 High |
| IL exceeds **fee income (2 weeks)** | Consider rebalance | 🟡 Medium |
| Price within **5% of range edge** | Prepare rebalance | 🟡 Medium |
| Price is **deep in range** (>10% from edges) | Hold — let fees accumulate | 🟢 Low |
| Position opened with **tight range** (price near edge) | Consider widening | 🟡 Medium |
| **Dynamic surge** in volatility (Meteora) | Assess if fees compensates | 🟡 Medium |

### Rebalance Checklist

Before rebalancing, check:

- [ ] **Current position value** — what's the position worth now?
- [ ] **Fees earned** — how much has this position generated?
- [ ] **IL estimate** — vs holding
- [ ] **Rebalance cost** — transaction fees + spread + slippage
- [ ] **New range selection** — wider (safer, lower yield) or narrower (riskier, higher yield)?
- [ ] **Gas conditions** — rebalance during low congestion

---

## Strategy Selection

### Strategy 1: The Reset (Default)

1. Close existing position (remove all liquidity)
2. Open new position centered on current price
3. Use same range width

**Best for:** Out-of-range positions, time-based rebalancing (weekly)

**Cost:** 2 transactions (remove + add) ≈ $0.02-$0.10

### Strategy 2: The Narrow

1. Open new position with **tighter** range
2. Keep or close old position

**Best for:** Stable price, high conviction, maximized fee earning

**Risk:** More frequent rebalancing needed

**Example:** If current range is ±30%, narrow to ±15%

### Strategy 3: The Widen

1. Open new position with **wider** range
2. Keep or close old position

**Best for:** Volatile market, less monitoring time

**Trade-off:** Lower capital efficiency = lower fee earnings

**Example:** If current range is ±15%, widen to ±30%

### Strategy 4: The Split

1. Split liquidity across 2-3 overlapping ranges
2. One narrow range (high yield), one wide range (safety net)

**Best for:** Advanced users with significant capital

**Example:** 60% in narrow range ±10%, 40% in wide range ±30%

### Strategy 5: The Harvest

1. Claim accumulated fees
2. Don't change position
3. Add harvested fees as additional liquidity

**Best for:** In-range positions with significant fee accumulation

**Cost:** 1 transaction (harvest) ≈ $0.01

---

## Range Selection Guide

Choosing your new range depends on volatility and fee tier:

| Token Pair | Typical Daily Volatility | Recommended Range Width | Fee Tier |
|------------|------------------------|------------------------|----------|
| Stablecoin (USDC/USDT) | <0.5% | ±1-2% | 0.01% |
| SOL/USDC | 3-8% | ±15-30% | 0.05% |
| ETH/SOL | 4-10% | ±20-40% | 0.30% |
| Altcoin (BONK, JUP) | 8-20% | ±30-60% | 1.00% |

### Formula: Optimal Range Width

```
optimal_width = daily_volatility × days_between_rebalance × safety_factor

where safety_factor = 1.5 to 2.0
```

**Example:** SOL/USDC at 5% daily volatility, 7-day rebalance cycle, 1.5× safety:
```
optimal_width = 5% × 7 × 1.5 = 52.5% total → ±26.25%
```

---

## Cost Analysis

| Action | Approx. Cost (SOL) | Est. USD |
|--------|-------------------|----------|
| Check position (read-only) | 0 SOL | $0.00 |
| Harvest fees | 0.000005 SOL | ~$0.001 |
| Rebalance (remove + add) | 0.00002-0.0001 SOL | ~$0.005-0.03 |
| Emergency rebalance (priority fee) | 0.0001-0.001 SOL | ~$0.03-0.30 |

**Rule:** Don't rebalance if the cost exceeds 1% of the position's monthly fee earnings.

---

## Rebalance Output

```json
{
  "position": "SOL/USDC (Orca 0.30%)",
  "current_range": "$125.00 - $175.00",
  "current_price": "$150.00",
  "status": "in_range (center)",
  "recommendation": "HOLD",
  "reason": "Price well within range, fees accumulating. No rebalance needed.",
  "metrics": {
    "current_value": "$2,604",
    "fees_earned_30d": "$18.50",
    "il_estimate": "-0.82%",
    "rebalance_cost": "$0.01",
    "break_even_days": "45 days of fees"
  },
  "alternatives": [
    {
      "strategy": "NARROW",
      "new_range": "$135.00 - $165.00",
      "expected_yield_increase": "+35%",
      "rebalance_cost": "$0.01",
      "risk": "Higher rebalance frequency"
    }
  ]
}
```

---

## Related

- `skill/position-manager.md` — Core skill
- `skill/impermanent-loss.md` — IL calculation (needed for rebalance decisions)
- `scripts/rebalance-check.py` — Python implementation
