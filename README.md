# Position Manager Skill

> **CLMM position manager for Orca Whirlpools / Raydium CLMM / Meteora DLMM** — track impermanent loss, alert on out-of-range positions, and suggest rebalances.

A production-grade AI skill for [Solana AI Kit](https://github.com/solanabr/solana-ai-kit) that turns any coding agent into a concentrated liquidity position manager.

---

## The Problem

Concentrated Liquidity Market Makers (CLMMs) on Solana — Orca Whirlpools, Raydium CLMM, and Meteora DLMM — let LPs earn higher fees by concentrating capital in a price range. But managing these positions is tedious:

- **Out-of-range detection** — monitoring tick ranges manually is error-prone
- **Impermanent Loss (IL)** — hard to calculate without pulling historical data
- **Rebalance decisions** — when to harvest fees vs. adjust range is non-obvious
- **Cross-protocol** — different SDKs, different tick math, different conventions

This skill solves all of the above. One command to see your full LP portfolio, out-of-range alerts, IL estimates, and rebalance suggestions.

---

## Quick Start

```bash
git clone https://github.com/solanabr/position-manager-skill
cd position-manager-skill
./install.sh
```

Then ask your AI agent:

```
@positions track my Orca positions
@positions check IL for SOL/USDC
@positions suggest rebalance for my Meteora DLMM pools
```

---

## Structure

```
position-manager-skill/
├── SKILL.md                 # Entry point (progressive loading hub)
├── README.md                # ← You are here
├── install.sh               # Standard install (non-interactive)
├── install-custom.sh        # Custom install (interactive)
├── LICENSE                  # MIT
├── CLAUDE.md                # Root AI instructions
│
├── skill/
│   ├── position-manager.md  # Core skill — overview, setup, common ops
│   ├── orca-whirlpools.md   # Orca Whirlpools integration
│   ├── raydium-clmm.md      # Raydium CLMM integration
│   ├── meteora-dlmm.md      # Meteora DLMM integration
│   ├── impermanent-loss.md  # IL calculation methods + formulas
│   ├── rebalancing.md       # Rebalance strategies + decision logic
│   └── alerts-monitoring.md # Alert triggers + position monitoring
│
├── agents/
│   └── position-manager-agent.md  # Agent personality + workflow config
│
├── commands/
│   └── commands.md          # Slash commands for Claude Code
│
├── references/
│   ├── orca-api.md          # Orca SDK references
│   ├── raydium-api.md       # Raydium SDK references
│   └── meteora-api.md       # Meteora SDK references
│
└── scripts/
    ├── track-positions.py   # Fetch and display positions from all protocols
    ├── calculate-il.py      # Impermanent loss calculator
    └── rebalance-check.py   # Rebalance suggestion engine
```

---

## Supported Protocols

| Protocol | Type | SDK | Tick Math |
|----------|------|-----|-----------|
| **Orca Whirlpools** | CLMM | `@orca-so/whirlpools-sdk` | sqrt(price) → tick |
| **Raydium CLMM** | CLMM | `@raydium-io/raydium-sdk` | Price → tick (custom) |
| **Meteora DLMM** | DLMM | `@meteora-ag/dlmm` | Bin steps (dynamic) |

---

## Key Features

- **Multi-protocol tracking** — one view of all your LP positions across Orca, Raydium, and Meteora
- **Live range status** — in-range / out-of-range with exact distance from current price
- **Impermanent Loss estimation** — compare hold-vs-LP with current vs entry prices
- **Fee accrual tracking** — accumulated fees since last harvest
- **Rebalance suggestions** — when to narrow/widen range, harvest, or exit
- **Alerts** — push notifications when a position goes out-of-range or IL exceeds threshold

---

## Requirements

- **Solana RPC endpoint** (Helius, Triton, or public — set via `RPC_ENDPOINT` or environment)
- **Read-only access** to wallet addresses holding LP positions (no private key needed)
- **Node.js 18+** (for protocol SDKs) or **Python 3.10+** (for scripts)

---

## Why This Skill?

> *"The best tool for Solana LP management shouldn't require a separate dashboard. Your AI agent should be able to check your positions, calculate IL, and suggest rebalances — all in natural language."*

Built for real Solana traders who manage concentrated liquidity positions and want AI-assisted monitoring without switching contexts.

---

## License

MIT — see [LICENSE](./LICENSE)

---

## Related

- [Solana AI Kit](https://github.com/solanabr/solana-ai-kit) — the main kit this skill extends
- [solana-game-skill](https://github.com/solanabr/solana-game-skill) — reference skill structure
- [solana-dev-skill](https://github.com/solana-foundation/solana-dev-skill) — core Solana dev skill
