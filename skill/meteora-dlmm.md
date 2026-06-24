# Meteora DLMM Integration

> **Meteora DLMM — Dynamic Liquidity Market Maker with bin-based concentrated liquidity.**
> Covers Meteora's unique DLMM implementation, bin system, and position management.

---

## SDK

Meteora DLMM SDK: `@meteora-ag/dlmm`

```bash
npm install @meteora-ag/dlmm @solana/web3.js
# or
yarn add @meteora-ag/dlmm @solana/web3.js
```

Meteora Docs: https://docs.meteora.ag/

---

## Architecture — Bin System

Meteora DLMM differs from Orca/Raydium CLMM in a fundamental way:

| Feature | Orca/Raydium CLMM | Meteora DLMM |
|---------|------------------|--------------|
| **Unit** | Continuous ticks | Discrete bins |
| **Range** | Lower/upper ticks | Lower/upper bin IDs |
| **Liquidity** | Evenly distributed across range | Custom per bin |
| **Fees** | Proportional to liquidity | Proportional to active bin share |
| **Price movement** | Ticks → continuous | Bins → jump to next bin |

### Bin Math

```
bin_step = pool's configurable step (e.g., 10, 20, 50, 100 basis points)
price(tokenB_per_tokenA) = 1.0001^(bin_id * bin_step)
bin_id = log_1.0001(price) / bin_step
```

| Bin Step | Price Change per Bin | Use Case |
|----------|---------------------|----------|
| 10 bps (0.1%) | 0.1% | Stable pairs |
| 20 bps (0.2%) | 0.2% | Major pairs (SOL/USDC) |
| 50 bps (0.5%) | 0.5% | Volatile pairs |
| 100 bps (1.0%) | 1.0% | Exotic pairs |

### Active Bin

The **active bin** is the bin containing the current pool price. Only the active bin earns trading fees at any given moment. Liquidity in non-active bins is idle until price reaches them.

---

## Reading Positions

### Via SDK

```typescript
import { DLMM } from "@meteora-ag/dlmm";
import { Connection, PublicKey } from "@solana/web3.js";

const connection = new Connection(RPC_ENDPOINT);

async function getMeteoraPositions(walletAddress) {
  const dlmmPools = await DLMM.getLbPairs(connection);

  const positions = [];

  for (const pool of dlmmPools) {
    const userPositions = await DLMM.getPosition(
      connection,
      pool.publicKey,
      walletAddress
    );

    if (userPositions && userPositions.length > 0) {
      for (const pos of userPositions) {
        const activeBin = pool.activeBin();
        const price = pool.fromBinIdToPrice(activeBin.binId);

        positions.push({
          pool: `${pool.tokenX.symbol}/${pool.tokenY.symbol}`,
          binLower: pos.lowerBinId,
          binUpper: pos.upperBinId,
          activeBin: activeBin.binId,
          currentPrice: price,
          status: activeBin.binId >= pos.lowerBinId && activeBin.binId <= pos.upperBinId
            ? 'in_range' : 'out_of_range',
          totalLiquidity: pos.totalLiquidity,
          feesEarned: pos.fees.earned,
        });
      }
    }
  }

  return positions;
}
```

---

## Meteora-Specific Features

### Dynamic Fees

Meteora pools can adjust fees dynamically based on volatility:

```
base_fee = 0.01% - 0.05% (per bin step, depending on pool config)
dynamic_surcharge = up to 10× base fee during high volatility
```

This means fee income can spike during volatile periods — track both base and effective APY.

### Bin Liquidity Distribution

Meteora supports custom distribution curves:

| Distribution | Description | Best For |
|-------------|-------------|----------|
| **Uniform** | Equal liquidity in all bins | Predictable ranges |
| **Spot** | Concentrated in few bins | Tight ranges, high yield |
| **Curve** | Gaussian distribution | Balanced risk/reward |

### Dual-Sided vs Single-Sided

Meteora supports both:
1. **Dual-sided** — provide both tokens (standard LP)
2. **Single-sided** — provide one token only (advanced)

When tracking, add `positionType: 'dual' | 'single'` to distinguish.

---

## Commands

```
@meteora list positions [wallet]      → list all Meteora DLMM positions
@meteora status [pool]                → detailed position status
@meteora bins [pool]                  → show bin distribution
@meteora il [position]                → IL estimate
@meteora rebalance [position]         → suggest bin range adjustment
@meteora harvest [position]           → claim accumulated fees
```

---

## Comparison: Meteora vs Orca/Raydium

| Metric | Orca | Raydium | Meteora |
|--------|------|---------|---------|
| Liquidity model | Continuous | Continuous | Discrete bins |
| Fee earning | Anywhere in range | Anywhere in range | Active bin only |
| Custom distribution | No (uniform) | No (uniform) | Yes (uniform/spot/curve) |
| Dynamic fees | No | No | Yes |
| Single-sided LP | No | No | Yes |
| Price impact | Lower (CLOB) | Medium | Higher (bin gap) |

---

## Pitfalls

- **"My position isn't earning fees!"** → Check if the active bin is within your range. In DLMM, only the active bin earns fees.
- **Bin drift** → As price moves, bins shift. Your position range in price terms stays constant, but the active bin changes.
- **Dynamic fees surprise** → During volatile periods, fees can spike 10×. Monitor effective APY, not just base APY.
- **Multiple positions per pool** → Meteora allows multiple positions in the same pool with different ranges. Group by pool for reports.

---

## Reference

- Meteora DLMM SDK: https://www.npmjs.com/package/@meteora-ag/dlmm
- Docs: https://docs.meteora.ag/
- App: https://app.meteora.ag/
- SDK source: https://github.com/meteora-ag/dlmm-sdk
