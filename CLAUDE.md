# Position Manager Skill — CLAUDE.md

> Root-level Claude Code instructions for position-manager-skill.

## Overview

This is a Solana AI Kit skill addon for managing concentrated liquidity positions. It provides:
- Multi-protocol position tracking (Orca, Raydium, Meteora)
- Impermanent loss calculation
- Rebalance suggestions
- Automated alerts

## Tech Stack

- **Language:** TypeScript (SDK integrations) + Python (CLI scripts)
- **Target framework:** Claude Code / Codex (Solana AI Kit)
- **Solana SDKs:** `@orca-so/whirlpools-sdk`, `@raydium-io/raydium-sdk`, `@meteora-ag/dlmm`
- **RPC:** Any Solana RPC endpoint (Helius, Triton, public)

## Architecture

Position-manager-skill follows the progressive-loading pattern:

```
SKILL.md (hub) → routes to sub-skills based on user intent
```

## Key Files

| File | Purpose |
|------|---------|
| `SKILL.md` | Entry point — always load first |
| `skill/position-manager.md` | Core skill — generic position ops |
| `skill/orca-whirlpools.md` | Orca-specific docs |
| `skill/raydium-clmm.md` | Raydium-specific docs |
| `skill/meteora-dlmm.md` | Meteora-specific docs |
| `skill/impermanent-loss.md` | IL calculation |
| `skill/rebalancing.md` | Rebalance strategies |
| `scripts/track-positions.py` | Position fetcher |
| `scripts/calculate-il.py` | IL calculator |
| `scripts/rebalance-check.py` | Rebalance analyzer |

## Environment Variables

```bash
export RPC_ENDPOINT="https://your-rpc-url.com"
export POSITION_MANAGER_WALLETS="wallet1,wallet2"
```

## Loading

When a user asks about LP positions, always load `SKILL.md` first, then route to the appropriate sub-skill based on their specific question.
