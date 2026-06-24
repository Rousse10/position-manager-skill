#!/usr/bin/env python3
"""
Position Manager — Rebalance Check
===================================
Analyzes positions and recommends rebalancing actions.

Usage:
    python3 scripts/rebalance-check.py <wallet_address>
    python3 scripts/rebalance-check.py <wallet_address> --alert
    python3 scripts/rebalance-check.py --threshold-il 3.0

Environment:
    RPC_ENDPOINT - Solana RPC URL
    POSITION_MANAGER_WALLETS - comma-separated wallet addresses
"""

import os
import sys
import json
import argparse
from datetime import datetime, timezone


def fetch_positions(wallet_address):
    """
    Fetch positions for a wallet. Demo mode returns sample data.

    In production, integrate with:
        - Orca: WhirlpoolClient.getPositions()
        - Raydium: raydium.account.getLiquidityPositionsByOwner()
        - Meteora: DLMM.getPosition()
    """
    # Sample positions (simulating real data)
    return [
        {
            "protocol": "Orca",
            "pool": "SOL/USDC",
            "fee_tier": 0.003,  # 0.30%
            "lower_price": 125.00,
            "upper_price": 175.00,
            "current_price": 172.00,
            "entry_price": 150.00,
            "liquidity_usd": 2500.00,
            "fees_earned_30d": 18.50,
            "il_estimate_pct": -1.2,
            "days_open": 14,
        },
        {
            "protocol": "Orca",
            "pool": "SOL/USDC-LOW",
            "fee_tier": 0.0005,  # 0.05%
            "lower_price": 140.00,
            "upper_price": 160.00,
            "current_price": 172.00,
            "entry_price": 150.00,
            "liquidity_usd": 1000.00,
            "fees_earned_30d": 2.10,
            "il_estimate_pct": -12.5,
            "days_open": 20,
        },
        {
            "protocol": "Meteora",
            "pool": "JUP/SOL",
            "fee_tier": 0.0005,  # 0.05%
            "lower_price": 0.85,
            "upper_price": 1.10,
            "current_price": 1.05,
            "entry_price": 0.95,
            "liquidity_usd": 1200.00,
            "fees_earned_30d": 8.10,
            "il_estimate_pct": -0.45,
            "days_open": 7,
        },
    ]


def estimate_tx_cost():
    """Estimate current Solana transaction cost in USD."""
    # Approximate: SOL at $180, compute budget 400K, priority fee low
    return 0.01  # USD


def analyze_for_rebalance(position):
    """
    Analyze a position and determine if rebalancing is needed.

    Returns recommendation dict.
    """
    p = position
    in_range = p["lower_price"] <= p["current_price"] <= p["upper_price"]

    # Distance to range edge (as percentage of range width)
    range_width = p["upper_price"] - p["lower_price"]
    if range_width == 0:
        return {
            "pool": p["pool"],
            "status": "error",
            "message": "Zero-width range"
        }

    if in_range:
        distance_to_lower = p["current_price"] - p["lower_price"]
        distance_to_upper = p["upper_price"] - p["current_price"]
        distance_to_edge_pct = min(distance_to_lower, distance_to_upper) / range_width * 100
        near_edge = distance_to_edge_pct < 10

        # Fee income vs IL
        monthly_fees = p["fees_earned_30d"]
        il_value = (p["il_estimate_pct"] / 100) * p["liquidity_usd"]
        il_recovery_days = abs(il_value / monthly_fees * 30) if monthly_fees > 0 else float('inf')

        if near_edge:
            return {
                "pool": p["pool"],
                "protocol": p["protocol"],
                "status": "prepare_rebalance",
                "severity": "MEDIUM",
                "message": f"Price at edge of range ({distance_to_edge_pct:.1f}%). Prepare rebalance.",
                "suggested_action": "WIDEN_OR_RESET",
                "current_range": f"${p['lower_price']:.2f} - ${p['upper_price']:.2f}",
                "current_price": p["current_price"],
                "il_estimate": p["il_estimate_pct"],
                "rebalance_cost": estimate_tx_cost() * 2,
            }
        elif il_recovery_days > 14 and il_recovery_days < float('inf'):
            return {
                "pool": p["pool"],
                "protocol": p["protocol"],
                "status": "consider_rebalance",
                "severity": "MEDIUM",
                "message": f"IL ({p['il_estimate_pct']:.1f}%) would take {il_recovery_days:.0f}d of fees to recover.",
                "suggested_action": "EVALUATE",
                "current_range": f"${p['lower_price']:.2f} - ${p['upper_price']:.2f}",
                "current_price": p["current_price"],
                "il_estimate": p["il_estimate_pct"],
                "rebalance_cost": estimate_tx_cost() * 2,
            }
        else:
            return {
                "pool": p["pool"],
                "protocol": p["protocol"],
                "status": "hold",
                "severity": "LOW",
                "message": "Position in range and fees accumulating. No action needed.",
                "suggested_action": "HOLD",
                "current_range": f"${p['lower_price']:.2f} - ${p['upper_price']:.2f}",
                "current_price": p["current_price"],
                "il_estimate": p["il_estimate_pct"],
                "rebalance_cost": estimate_tx_cost() * 2,
            }
    else:
        # Out of range
        return {
            "pool": p["pool"],
            "protocol": p["protocol"],
            "status": "rebalance_needed",
            "severity": "HIGH",
            "message": f"Position is out of range! Price ${p['current_price']:.2f} is outside ${p['lower_price']:.2f}-${p['upper_price']:.2f}",
            "suggested_action": "REBALANCE",
            "current_range": f"${p['lower_price']:.2f} - ${p['upper_price']:.2f}",
            "current_price": p["current_price"],
            "il_estimate": p["il_estimate_pct"],
            "rebalance_cost": estimate_tx_cost() * 2,
        }


def format_rebalance_report(recommendations, wallet):
    """Format rebalance recommendations as a readable report."""
    print(f"\n🔄 Rebalance Check Report")
    print(f"   Wallet: {wallet[:8]}...{wallet[-4:]}")
    print(f"   Time:   {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print(f"   {'=' * 60}")
    print()

    urgent = [r for r in recommendations if r["status"] == "rebalance_needed"]
    warnings = [r for r in recommendations if r["severity"] == "MEDIUM"]
    ok = [r for r in recommendations if r["status"] == "hold"]

    # Summary
    print(f"   Summary:")
    print(f"      🔴 {len(urgent)} need immediate rebalance")
    print(f"      🟡 {len(warnings)} need attention")
    print(f"      🟢 {len(ok)} are fine")
    print()

    # Urgent
    if urgent:
        print(f"   {'=' * 60}")
        print(f"   🔴 URGENT — Rebalance Now")
        print(f"   {'=' * 60}")
        for r in urgent:
            print(f"\n   {r['protocol']} — {r['pool']}")
            print(f"   ⛔ {r['message']}")
            print(f"   Range: {r['current_range']} | Current: ${r['current_price']:.2f}")
            print(f"   IL: {r['il_estimate']:.1f}%")
            print(f"   → Action: {r['suggested_action']} (est. ${r['rebalance_cost']:.2f})")

    # Warnings
    if warnings:
        print(f"\n   {'=' * 60}")
        print(f"   🟡 ATTENTION — Monitor These")
        print(f"   {'=' * 60}")
        for r in warnings:
            print(f"\n   {r['protocol']} — {r['pool']}")
            print(f"   ⚠️  {r['message']}")
            print(f"   → {r['suggested_action']}")

    # OK
    if ok:
        print(f"\n   {'=' * 60}")
        print(f"   🟢 HEALTHY — No Action Needed")
        print(f"   {'=' * 60}")
        for r in ok:
            print(f"   ✅ {r['protocol']} — {r['pool']}: {r['message']}")

    print()


def main():
    parser = argparse.ArgumentParser(
        description="Check positions and recommend rebalancing"
    )
    parser.add_argument("wallet", nargs="?", help="Wallet address to check")
    parser.add_argument("--alert", action="store_true",
                        help="Alert mode — emit JSON for integration")
    parser.add_argument("--json", action="store_true", help="JSON output")
    parser.add_argument("--threshold-il", type=float, default=3.0,
                        help="IL threshold %% for alerts")
    args = parser.parse_args()

    wallet = args.wallet
    if not wallet:
        wallet = os.environ.get("POSITION_MANAGER_WALLETS", "").split(",")[0]
        if not wallet:
            wallet = "DEMO_WALLET"
            print(f"ℹ️  Using demo mode. Provide a wallet address for real checks.")

    positions = fetch_positions(wallet)
    recommendations = [analyze_for_rebalance(p) for p in positions]

    if args.json or args.alert:
        output = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "wallet": wallet,
            "total_positions": len(recommendations),
            "urgent": sum(1 for r in recommendations if r["status"] == "rebalance_needed"),
            "recommendations": recommendations,
        }
        print(json.dumps(output, indent=2, default=str))
    else:
        format_rebalance_report(recommendations, wallet)


if __name__ == "__main__":
    main()
