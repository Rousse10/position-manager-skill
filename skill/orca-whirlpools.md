# Orca Whirlpools Integration

> **Orca Whirlpools — Solana's original CLMM DEX.**
> Covers SDK usage, position reading, tick math, and Orca-specific commands.

---

## SDK

Orca Whirlpools SDK: `@orca-so/whirlpools-sdk`

```bash
npm install @orca-so/whirlpools-sdk @solana/web3.js
# or
yarn add @orca-so/whirlpools-sdk @solana/web3.js
```

Orca Dev Docs: https://orca-so.gitbook.io/orca-developer-portal/

---

## Tick Math (Orca Specific)

Orca uses the standard Uniswap V3 tick convention:

```
price = 1.0001^tick
tick = log_1.0001(price)
```

| Tick | Price (SOL/USDC) |
|------|------------------|
| 100000 | $22,026.47 |
| 90000 | $8,095.30 |
| 80000 | $2,975.72 |
| 70000 | $1,093.73 |
| 60000 | $402.03 |
| 50000 | $147.78 |
| 40000 | $54.32 |

**Tick Spacing per Fee Tier:**

| Fee Tier | Tick Spacing | Approx. Price Range Width |
|----------|-------------|---------------------------|
| 0.01% | 1 | ~0.01% |
| 0.05% | 4 | ~0.04% |
| 0.30% | 16 | ~0.16% |
| 1.00% | 128 | ~1.28% |
| 2.00% | 256 | ~2.56% |

---

## Reading Positions

### Via SDK

```typescript
import { WhirlpoolClient, buildWhirlpoolClient } from "@orca-so/whirlpools-sdk";
import { Connection, PublicKey } from "@solana/web3.js";

const connection = new Connection(RPC_ENDPOINT);
const client = buildWhirlpoolClient(connection);

// Get all positions for a wallet
const positions = await client.getPositions(walletAddress);

for (const position of positions) {
  const pool = await position.getPool();
  const tickData = pool.getTickData();

  console.log(`Pool: ${pool.getTokenMintA()}/${pool.getTokenMintB()}`);
  console.log(`Range: tick ${position.tickLower} → ${position.tickUpper}`);
  console.log(`Current tick: ${tickData.tick}`);
  console.log(`Status: ${position.isInRange() ? '✅ In range' : '❌ Out of range'}`);
  console.log(`Liquidity: ${position.liquidity}`);
  console.log(`Fees owed: ${position.feesOwedA} / ${position.feesOwedB}`);
}
```

### Via Python (Alternative — no SDK, raw RPC)

```python
from solders.pubkey import Pubkey
from solana.rpc.api import Client
import json

def get_orca_positions(wallet_address, rpc_endpoint):
    """Fetch Orca Whirlpool positions via RPC."""
    client = Client(rpc_endpoint)

    # Orca Whirlpool Position NFT program ID
    ORCA_POSITION_PROGRAM = "F9phqSq3qP6PqTKVcJ7yqJC9E5XzYQz7FLkBQVdBVxVY"

    # Get all token accounts for the wallet
    token_accounts = client.get_token_accounts_by_owner(
        Pubkey.from_string(wallet_address)
    )

    # Filter for Orca position NFTs
    positions = []
    for acc in token_accounts:
        mint = acc.account.data.parsed['info']['mint']
        amount = acc.account.data.parsed['info']['tokenAmount']['uiAmount']

        if amount and amount > 0:
            # Check if this mint is an Orca Whirlpool position
            # (You'd check the mint authority or use getAccountInfo)
            positions.append({
                "mint": mint,
                "amount": amount
            })

    return positions
```

---

## Orca-Specific Analysis

### Full Range Position Detection

Orca supports both:
1. **Concentrated** — custom tick range (tracked)
2. **Full range** — covers all prices (min_tick to max_tick, less capital efficient)

Full range positions are less interesting for tracking — they never go out of range. Focus on concentrated positions.

### Fee Harvesting

Orca positions accrue fees that can be harvested:

```typescript
const tx = await position.collectFees(wallet);
console.log(`Harvested: ${tx.feesA} / ${tx.feesB}`);
```

Track `feesOwedA` and `feesOwedB` — if they exceed 2× the cost of a harvest tx ($0.01-$0.05), recommend harvesting.

### Adding/Removing Liquidity

```typescript
// Increase position
const increaseTx = await position.increaseLiquidity(amountA, amountB, slippageTolerance);

// Decrease position (partial or full)
const decreaseTx = await position.decreaseLiquidity(liquidityAmount, slippageTolerance);
```

---

## Commands

```
@orca list positions [wallet]          → list all Orca positions
@orca status [pool]                    → detailed position status
@orca harvest [position]               → harvest earned fees
@orca il [position]                    → IL estimate for this position
@orca adjust [position] [new range]    → suggest rebalance with new range
```

---

## Reference

- Orca SDK: https://www.npmjs.com/package/@orca-so/whirlpools-sdk
- Orca Dev Portal: https://orca-so.gitbook.io/orca-developer-portal/
- Mainnet: https://www.orca.so/
- SDK source: https://github.com/orca-so/whirlpools-sdk
