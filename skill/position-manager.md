# Position Manager — Core Skill

> **Core skill: portfolio-level position tracking across all supported protocols.**
> Load this first when the user asks for a general overview or wants to track positions.

---

## Concepts

### Concentrated Liquidity Market Maker (CLMM)

CLMMs let LPs provide liquidity within a custom price range `[lower_tick, upper_tick]`. Capital is only active when the market price is inside this range. Outside the range, the position is 100% in one asset and earns no fees.

### Key Terms

| Term | Definition |
|------|------------|
| **Tick** | Discrete price bucket. Each tick represents a 0.01% price step (Orca) or custom step (Raydium, Meteora). |
| **Tick spacing** | Gap between usable ticks — varies per pool (e.g. Orca: 2/4/64/128) |
| **Current tick** | The active tick where the pool's current price falls |
| **In-range** | `lower_tick ≤ current_tick ≤ upper_tick` — position earning fees |
| **Out-of-range** | `current_tick < lower_tick` (100% in Token A) or `current_tick > upper_tick` (100% in Token B) |
| **Liquidity** | The concentrated capital amount, measured in virtual liquidity units |
| **Fee tier** | Pool fee rate (e.g. 0.01%, 0.05%, 0.30%, 1.00%) |
| **Impermanent Loss** | Value difference between holding vs LP-ing when price moves |

---

## Common Commands

### 1. Connect to Solana RPC

```bash
# Set RPC endpoint
export RPC_ENDPOINT="https://rpc.helius.com/api-key"
# Or use env file
echo "RPC_ENDPOINT=https://rpc.helius.com/api-key" > .env
```

### 2. List Tracked Wallets

```bash
# Set tracked wallets
export POSITION_MANAGER_WALLETS="Gx1...abc,Dz9...xyz"
```

### 3. Run Portfolio Scan

```bash
python3 scripts/track-positions.py $WALLET_ADDRESS
```

### 4. Get Position Summary

```python
# Example output format
{
  "wallet": "Gx1...abc",
  "positions": [
    {
      "protocol": "Orca",
      "pool": "SOL/USDC",
      "fee_tier": "0.30%",
      "lower_tick": 10000,
      "upper_tick": 20000,
      "current_tick": 15000,
      "status": "in_range",
      "liquidity": "1,234.56",
      "fees_earned": "12.34 USDC",
      "il_estimate": "1.2%"
    }
  ]
}
```

---

## Position Status Matrix

| Current Price vs Range | Position State | Fee Earning | IL Risk | Action Needed |
|---|---|---|---|---|
| Inside range | ✅ Active | ✅ Yes | 📈 Accruing | Monitor |
| Below range | 💤 100% Token A | ❌ No | ✅ Fixed | Consider rebalance |
| Above range | 💤 100% Token B | ❌ No | ✅ Fixed | Consider rebalance |
| Near edge (within 5%) | ⚠️ Watch | ✅ Yes | 📈 Accruing | Prepare rebalance |

---

## Output Format (Standardized)

When displaying position data, always use this table format:

```
| Protocol | Pool | Fee | Range | Price | Status | Liquidity | Fees | Est. IL |
|----------|------|-----|-------|-------|--------|-----------|------|---------|
| Orca     | SOL/USDC | 0.30% | [$120-$180] | $150 | ✅ In ⬆ | $2,500 | $4.20 | 1.1% |
| Raydium  | BONK/SOL | 1.00% | [0.0001-0.0005] | 0.0003 | ✅ In ⬇ | $800 | $0.50 | 3.2% |
| Meteora  | JUP/SOL | 0.05% | bin 42-58 | bin 51 | ✅ In ➡ | $1,200 | $8.10 | 0.8% |
```

---

## Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| "RPC timeout" | Switch to paid RPC (Helius/Triton) or retry with fallback |
| "No positions found" | Verify wallet has LP NFTs or confirm protocol correctly identified |
| "Tick math off" | Different protocols use different sqrt(price) → tick conversions. Use protocol-specific references. |
| "IL calculation shows negative" | That's correct — IL is always ≤ 0 (never positive vs holding) |

---

## Related Skills

- `skill/impermanent-loss.md` — Detailed IL calculation
- `skill/rebalancing.md` — Rebalance strategies
- `skill/alerts-monitoring.md` — Setting up alerts
- `skill/orca-whirlpools.md` — Orca-specific commands
- `skill/raydium-clmm.md` — Raydium-specific commands
- `skill/meteora-dlmm.md` — Meteora-specific commands
