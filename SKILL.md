# Position Manager Skill — Entry Point

> **Progressive-loading hub for the Position Manager skill.**
> Loads the right sub-skill based on user intent. Token-efficient — only loads what's needed.

## Trigger

Load when the user asks about:

- LP positions, CLMM, concentrated liquidity
- Impermanent loss tracking
- Orca Whirlpools, Raydium CLMM, Meteora DLMM
- Rebalancing or range adjustment
- Fee harvesting
- "track my positions", "check my LPs", "show pools"

## Quick Command Reference

```
@positions list             → show all tracked positions
@positions status <pool>    → detailed status of one position
@positions il <pool>        → impermanent loss estimate
@positions rebalance <pool> → rebalance suggestion
@positions alert <pool>     → set out-of-range alert
```

## Routing — Load the Right Sub-Skill

### By Protocol

| If user mentions... | Load → |
|---|---|
| Orca, Whirlpools | `skill/orca-whirlpools.md` |
| Raydium, CLMM | `skill/raydium-clmm.md` |
| Meteora, DLMM, bin step | `skill/meteora-dlmm.md` |

### By Task

| If user asks to... | Load → |
|---|---|
| Track/general overview | `skill/position-manager.md` |
| Calculate or explain IL | `skill/impermanent-loss.md` |
| Rebalance or adjust range | `skill/rebalancing.md` |
| Set up alerts / monitoring | `skill/alerts-monitoring.md` |

### Load All (Full Context)

When the user says "full report", "everything", or starts a focused session:

```yaml
load:
  - skill/position-manager.md
  - skill/orca-whirlpools.md
  - skill/raydium-clmm.md
  - skill/meteora-dlmm.md
  - skill/impermanent-loss.md
  - skill/rebalancing.md
  - skill/alerts-monitoring.md
  - references/orca-api.md
  - references/raydium-api.md
  - references/meteora-api.md
```

---

## Environment Variables

```bash
# Required (at least one)
export RPC_ENDPOINT="https://your-rpc.helius.com/api-key"
# Optional
export POSITION_MANAGER_WALLETS="wallet1,wallet2,..."  # comma-separated
export ALERT_THRESHOLD_IL=5.0  # alert if IL > 5%
export ALERT_THRESHOLD_RANGE=10.0  # alert if price within 10% of range edge
```

---

## Scripts Quick Reference

```bash
# Track all positions for a wallet
python3 scripts/track-positions.py <wallet-address>

# Calculate IL for a specific position
python3 scripts/calculate-il.py --pool <pool-address> --entry-price <price>

# Check if rebalance is needed
python3 scripts/rebalance-check.py <wallet-address>
```

---

## Examples

```
User: "Show me my Orca positions"
Agent: Loads → skill/orca-whirlpools.md + scripts/track-positions.py
       Output → table of positions with range status and fees

User: "What's my IL on SOL/USDC?"
Agent: Loads → skill/impermanent-loss.md
       → Calculates and shows IL % with explanation

User: "Should I rebalance my Meteora DLMM pool?"
Agent: Loads → skill/meteora-dlmm.md + skill/rebalancing.md
       → Analyzes position and recommends action
```
