# Position Manager — Slash Commands

> Slash commands for Claude Code and CLI integration.

## Primary Commands

| Command | Description | Usage |
|---------|-------------|-------|
| `/positions list` | List all tracked LP positions | `/positions list [wallet]` |
| `/positions status` | Detailed status of a position | `/positions status <pool>` |
| `/positions il` | Impermanent loss estimate | `/positions il <pool> [entry_price]` |
| `/positions rebalance` | Rebalance recommendation | `/positions rebalance <pool>` |
| `/positions harvest` | Harvest accumulated fees | `/positions harvest <pool>` |
| `/positions alert` | Configure alerts | `/positions alert <pool> [threshold]` |
| `/positions scan` | Full portfolio scan | `/positions scan <wallet>` |

## Protocol-Specific Commands

| Command | Description |
|---------|-------------|
| `/orca list` | Orca Whirlpool positions |
| `/orca status` | Orca position detail |
| `/raydium list` | Raydium CLMM positions |
| `/raydium status` | Raydium position detail |
| `/meteora list` | Meteora DLMM positions |
| `/meteora status` | Meteora position detail |
| `/meteora bins` | Meteora bin distribution |

## Quick Commands

| Command | Description |
|---------|-------------|
| `/positions urgent` | Show only positions needing action |
| `/positions summary` | Brief overview of all positions |
| `/positions report` | Full report (all positions + metrics) |
| `/positions dashboard` | Watch mode — continuous monitoring |
