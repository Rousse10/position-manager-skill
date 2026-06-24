# Raydium CLMM Integration

> **Raydium CLMM — Solana's hybrid AMM + order book DEX.**
> Covers Raydium's CLMM implementation, SDK usage, and position management.

---

## SDK

Raydium SDK: `@raydium-io/raydium-sdk`

```bash
npm install @raydium-io/raydium-sdk @solana/web3.js
# or
yarn add @raydium-io/raydium-sdk @solana/web3.js
```

Raydium Docs: https://docs.raydium.io/

---

## Tick Math (Raydium Specific)

Raydium CLMM uses a variant of the Uniswap V3 formula:

```
sqrt_price = sqrt(price) * 2^64
tick = floor(log(sqrt(price) / sqrt(tick_spacing)) / log(1.0001) * tick_spacing)
```

**Key difference from Orca:** Raydium's tick indexing uses a different base offset. Always use the SDK's conversion functions rather than manual math.

```typescript
import { TickMath } from "@raydium-io/raydium-sdk";

// Price → Tick
const tick = TickMath.priceToTick(price, tokenADecimals, tokenBDecimals);

// Tick → Price
const price = TickMath.tickToPrice(tick, tokenADecimals, tokenBDecimals);
```

| Parameter | Raydium CLMM | Notes |
|-----------|-------------|-------|
| Base tick spacing | 1 | Multiplied by pool's `tickSpacing` |
| Sqrt price format | Q64.64 fixed point | Different from Orca's Q32.32 |
| Tick range | [-443636, 443636] | Same as Uniswap V3 |

---

## Reading Positions

### Via SDK

```typescript
import { Raydium, ApiV3 } from "@raydium-io/raydium-sdk";
import { Connection, PublicKey } from "@solana/web3.js";

const connection = new Connection(RPC_ENDPOINT);

async function getRaydiumPosition(walletAddress) {
  // Get all CLMM positions for wallet
  const raydium = await Raydium.load({ connection });

  // Raydium uses a Position NFT system similar to Orca
  const positions = await raydium.account.getLiquidityPositionsByOwner(walletAddress);

  for (const pos of positions) {
    const poolInfo = await raydium.api.fetchPoolInfoById(pos.poolId);

    const tickLower = pos.tickLower;
    const tickUpper = pos.tickUpper;
    const currentPrice = poolInfo.price;

    const status = (currentPrice >= tickLower && currentPrice <= tickUpper)
      ? 'in_range' : 'out_of_range';

    console.log(`Pool: ${poolInfo.coin}/${poolInfo.pcCoin}`);
    console.log(`Range: $${tickLower} → $${tickUpper}`);
    console.log(`Current: $${currentPrice}`);
    console.log(`Status: ${status}`);
    console.log(`Liquidity: ${pos.liquidity}`);
    console.log(`Fee growth: ${pos.feeGrowthInside}`);
  }
}
```

### Via API (Simpler)

```typescript
// Raydium provides an API endpoint for position data
const response = await fetch(`https://api-v3.raydium.io/clmm/positions?owner=${walletAddress}`);
const data = await response.json();
// data.data contains position info with pool, range, fees, etc.
```

---

## Raydium-Specific Features

### Concentrated vs. Standard Pools

Raydium runs both:
1. **Standard CP-AMM pools** (constant product — NOT tracked by this skill)
2. **CLMM pools** (concentrated liquidity — tracked)

When scanning, filter by `pos.version === 'CLMM'` to exclude standard pools.

### Fee Structure

| Fee Tier | Tick Spacing | Typical Pools |
|----------|-------------|---------------|
| 0.01% | 1 | Stable pairs (USDC/USDT) |
| 0.05% | 8 | Blue chips (SOL/USDC) |
| 0.25% | 16 | Volatile pairs |
| 1.00% | 64 | Exotic pairs |

### Range Order Detection

Raydium supports two types of CLMM positions:
1. **Standard LP** — earn fees from both directions
2. **Range orders** — effectively a limit order that sells one token for another as price moves

Detect range orders by checking if `liquidity / sqrt_range_width` is anomalously low — suggests the position is being used as a trading order, not an LP.

---

## Commands

```
@raydium list positions [wallet]      → list all Raydium CLMM positions
@raydium status [pool]                → detailed status
@raydium il [position]                → IL estimate
@raydium harvest [position]           → harvest fees
@raydium adjust [position] [new_range] → rebalance suggestion
```

---

## Common Pitfalls

| Pitfall | Solution |
|---------|----------|
| **Raydium SDK version mismatch** | Pin to `@raydium-io/raydium-sdk@1.5.x` — newer versions change APIs |
| **Mixed pool types** | Filter by `pos.version === 'CLMM'` to skip standard CP-AMM positions |
| **API rate limits** | Raydium API has aggressive rate limiting — use direct RPC for batch scans |
| **Position NFT not found** | Ensure wallet actually approved and created the position NFT |

---

## Reference

- Raydium SDK: https://www.npmjs.com/package/@raydium-io/raydium-sdk
- Raydium API V3: https://api-v3.raydium.io/
- Docs: https://docs.raydium.io/
- App: https://raydium.io/
