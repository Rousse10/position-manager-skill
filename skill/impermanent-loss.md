# Impermanent Loss Calculation

> **How to calculate Impermanent Loss (IL) for CLMM positions across all three protocols.**
> Includes formulas, edge cases, and practical calculation methods.

---

## What Is Impermanent Loss?

Impermanent Loss is the difference between:
1. **Holding** — simply holding the two tokens in your wallet
2. **LP-ing** — providing them as concentrated liquidity

IL is always negative (or zero). It represents an opportunity cost, not a cash loss — you still have the tokens, just potentially less value than if you'd held them.

---

## The Formula

### Basic IL (Standard AMM)

```
IL = 2√k / (1 + k) - 1

where k = new_price / original_price
```

| Price Change | IL (standard AMM) |
|-------------|-------------------|
| ±10% | -0.05% |
| ±25% | -0.31% |
| ±50% | -1.33% |
| ±100% (2×) | -5.66% |
| ±200% (3×) | -13.36% |
| ±500% (6×) | -27.76% |

### IL with Concentrated Range

CLMM positions amplify IL because capital is concentrated:

```
amplified_il = IL_standard × concentration_multiplier

concentration_multiplier = full_range_width / concentrated_range_width
```

**Example:**
- Full range: price 0 to ∞ (virtual)
- Your range: $100 to $200 (SOL/USDC)
- Price moves from $150 to $180 (20% move)
- Standard IL at ±20%: ~-0.20%
- Concentration factor: if your range covers 10% of full range, IL ~ -2.0%

---

## Practical Calculation

### Method 1: Current Position Valuation

```python
def calculate_il_for_position(
    token_a_amount: float,
    token_b_amount: float,
    entry_price: float,
    current_price: float,
    range_lower: float,
    range_upper: float,
):
    """
    Calculate IL for a CLMM position.

    The position has token_a (e.g., SOL) and token_b (e.g., USDC).
    entry_price: price at which the position was opened (token_a in token_b)
    current_price: current market price
    """

    # Value if held
    value_hold = (token_a_amount * current_price) + token_b_amount

    # Value if LP (current position value)
    value_lp = calculate_current_value(
        token_a_amount, token_b_amount, current_price,
        range_lower, range_upper
    )

    il = (value_lp - value_hold) / value_hold

    return {
        "il_pct": round(il * 100, 2),
        "value_hold": round(value_hold, 2),
        "value_lp": round(value_lp, 2),
        "difference": round(value_lp - value_hold, 2),
    }


def calculate_current_value(
    a, b, current_price, lower, upper
):
    """
    Calculate what the LP position is worth at current price.

    When in range: standard AMM math with concentrated factor
    When out of range: 100% in one token
    """
    if current_price >= lower and current_price <= upper:
        # In range — both tokens active
        # Simplified: use concentrated LP formula
        midpoint = (upper + lower) / 2
        factor = abs(current_price - midpoint) / (upper - lower) * 2

        token_a_at_current = a * (1 - factor)
        token_b_at_current = b + (a * factor * current_price)

        return token_a_at_current * current_price + token_b_at_current
    elif current_price < lower:
        # Below range — 100% in token B
        return b
    else:
        # Above range — 100% in token A
        return a * current_price
```

### Method 2: Fee-Adjusted IL

For a more complete picture, include earned fees:

```
net_il = position_lp_value + fees_earned - hold_value
net_il_pct = net_il / hold_value
```

This is the true PnL of the LP position vs holding.

---

## When IL Matters

| Scenario | IL Impact | Action |
|----------|-----------|--------|
| Stable pair (USDC/USDT) | ❌ Minimal (~0% IL) | Rebalance rarely needed |
| Blue chip (SOL/USDC) at ±10% | ⚠️ Small (~0.05% IL) | Monitor, fees likely cover it |
| Blue chip at ±50% | 🚨 Significant (~1.3% IL) | Check if fees offset IL |
| Volatile pair at ±200% | 🔴 Severe (~5.7% IL) | Likely worth rebalancing |
| Out-of-range + large move | 🔴 Complete IL locked | Must rebalance to recover |

---

## IL vs Fee Break-Even

| Fee Tier | Annualized Fee APY | Daily Fee Rate | Break-Even IL | Days to Recover 1% IL |
|----------|-------------------|----------------|---------------|----------------------|
| 0.01% | 1-2% | 0.003-0.006% | Minor move | ~500 days |
| 0.05% | 5-15% | 0.014-0.041% | 5% move | ~25-70 days |
| 0.30% | 10-30% | 0.027-0.082% | 25% move | ~13-37 days |
| 1.00% | 20-60% | 0.055-0.164% | 50% move | ~6-18 days |

**Rule of thumb:** If IL exceeds 2 weeks of fee income, seriously consider rebalancing.

---

## IL Dashboard Output

```json
{
  "pool": "SOL/USDC (Orca 0.30%)",
  "entry_price": 150.00,
  "current_price": 175.00,
  "price_change_pct": 16.67,
  "il_pct": -0.82,
  "fees_earned_usdc": 4.50,
  "net_position_value": 2604.50,
  "hold_value": 2620.00,
  "net_pnl": -15.50,
  "net_pnl_pct": -0.59,
  "recommendation": "Monitor — fees partially offsetting IL"
}
```

---

## Related

- `skill/position-manager.md` — Core skill
- `skill/rebalancing.md` — When and how to rebalance based on IL
- `scripts/calculate-il.py` — Python implementation
