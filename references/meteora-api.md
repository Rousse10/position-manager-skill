# Meteora DLMM API Reference

## SDK Package
- `@meteora-ag/dlmm` (npm)
- Version: latest

## Key Imports
```typescript
import { DLMM } from "@meteora-ag/dlmm";
import { Connection, PublicKey } from "@solana/web3.js";
```

## Core Methods

| Method | Description |
|--------|-------------|
| `DLMM.getLbPairs(connection)` | Get all DLMM pools |
| `DLMM.getPosition(connection, poolPubkey, wallet)` | Get position in a pool |
| `pool.activeBin()` | Get active bin (current price bin) |
| `pool.fromBinIdToPrice(binId)` | Convert bin ID to price |
| `pool.fromPriceToBinId(price)` | Convert price to nearest bin ID |

## Bin Math
```
bin_step = pool's configurable parameter (10, 20, 50, 100 bps)
price = 1.0001^(bin_id * bin_step)
```

## Links
- NPM: https://www.npmjs.com/package/@meteora-ag/dlmm
- Docs: https://docs.meteora.ag/
- App: https://app.meteora.ag/
- SDK source: https://github.com/meteora-ag/dlmm-sdk
