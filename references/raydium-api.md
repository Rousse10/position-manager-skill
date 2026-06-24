# Raydium CLMM API Reference

## SDK Package
- `@raydium-io/raydium-sdk` (npm)
- Version: `1.5.x` (recommended, stable)

## Key Imports
```typescript
import { Raydium, ApiV3, TickMath } from "@raydium-io/raydium-sdk";
import { Connection, PublicKey } from "@solana/web3.js";
```

## Core Methods

| Method | Description |
|--------|-------------|
| `raydium.account.getLiquidityPositionsByOwner(wallet)` | Get all positions |
| `TickMath.priceToTick(price, decimalsA, decimalsB)` | Convert price to tick |
| `TickMath.tickToPrice(tick, decimalsA, decimalsB)` | Convert tick to price |
| `api.fetchPoolInfoById(poolId)` | Get pool info from Raydium API |

## REST API
```typescript
// Position data
GET https://api-v3.raydium.io/clmm/positions?owner=<wallet>

// Pool info
GET https://api-v3.raydium.io/clmm/pools

// Price feed
GET https://api-v3.raydium.io/price
```

## Links
- NPM: https://www.npmjs.com/package/@raydium-io/raydium-sdk
- API: https://api-v3.raydium.io/
- Docs: https://docs.raydium.io/
- App: https://raydium.io/
