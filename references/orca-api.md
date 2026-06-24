# Orca Whirlpools API Reference

## SDK Package
- `@orca-so/whirlpools-sdk` (npm)
- `@orca-so/whirlpools-client` (lower-level)

## Key Imports
```typescript
import { WhirlpoolClient, buildWhirlpoolClient } from "@orca-so/whirlpools-sdk";
import { Connection, PublicKey } from "@solana/web3.js";
```

## Core Methods

| Method | Description |
|--------|-------------|
| `getPositions(wallet)` | Get all positions for a wallet |
| `getPool(address)` | Get pool by address |
| `getTickData()` | Get current tick data |
| `isInRange()` | Check if position is in range |
| `collectFees(wallet)` | Harvest accumulated fees |
| `increaseLiquidity(amount, slippage)` | Add more liquidity |
| `decreaseLiquidity(amount, slippage)` | Remove liquidity |

## RPC Calls (Raw)
```typescript
// Fetch position accounts
const accounts = await connection.getProgramAccounts(ORCA_WHIRLPOOL_PROGRAM_ID);
```

## Links
- NPM: https://www.npmjs.com/package/@orca-so/whirlpools-sdk
- Docs: https://orca-so.gitbook.io/orca-developer-portal/
- App: https://www.orca.so/
