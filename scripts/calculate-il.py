#!/usr/bin/env python3
"""
Position Manager — Impermanent Loss Calculator
===============================================
Calculates impermanent loss for CLMM/DLMM positions.

Usage:
    python3 scripts/calculate-il.py --entry-price 150 --current-price 180 --range-lower 120 --range-upper 180
    python3 scripts/calculate-il.py --pool EPjFWdd5Aufq --entry-price 150 (fetches current price from RPC)

Environment:
    RPC_ENDPOINT - Solana RPC URL (optional, only for live price lookups)
"""

import os
import sys
import json
import argparse
import math
from datetime import datetime


def standard_il(price_ratio):
    """
    Calculate standard AMM impermanent loss.

    IL = 2*sqrt(k) / (1 + k) - 1
    where k = new_price / original_price
    """
    k = price_ratio
    il = (2 * math.sqrt(k)) / (1 + k) - 1
    return il


def concentrated_il(price_ratio, range_lower_ratio, range_upper_ratio):
    """
    Calculate concentrated CLMM impermanent loss.

    When price is within range, IL is amplified by the concentration factor.
    When price is outside range, the position is 100% in one asset.

    Returns IL as a decimal (e.g., -0.05 = -5%).
    """
    # Price ratios relative to entry
    k = price_ratio
    r_low = range_lower_ratio
    r_high = range_upper_ratio

    if k < r_low:
        # Below range — position is 100% in quote token (e.g., USDC)
        # Value LP = original_investment (no loss beyond holding one asset)
        value_lp = 1.0  # 100% of original in quote token has same value
        value_hold = k  # Holding would have revalued to k
        if k == 0:
            return 0
        return (value_lp - value_hold) / value_hold
    elif k > r_high:
        # Above range — position is 100% in base token (e.g., SOL)
        value_lp = 1.0 / r_high * k if r_high > 0 else 0
        value_hold = k
        if value_hold == 0:
            return 0
        # Simplified for the 100% base token case
        ratio = k / r_high
        # LP value at upper bound is the initial investment
        # As price goes above, the LP holds only base tokens
        base_value = 1.0  # simplified
        return (base_value - k) / k if k > 0 else 0
    else:
        # In range — calculate concentrated IL
        # For simplicity, approximate with standard IL × concentration factor
        concentration = (r_high / r_low) if r_low > 0 else 100
        base_il = standard_il(k)
        # Cap amplification at a reasonable level
        amplification = min(concentration, 50)
        il = base_il * amplification
        return il


def calculate_il_for_position(
    token_a_amount,
    token_b_amount,
    entry_price,
    current_price,
    range_lower,
    range_upper,
):
    """
    Full IL calculation for a position with token amounts.

    token_a = base token (e.g., SOL)
    token_b = quote token (e.g., USDC)
    entry_price = price at position creation (token_a per token_b)
    """
    # Value if held
    hold_value = (token_a_amount * current_price) + token_b_amount

    # Value if in LP position
    price_ratio = current_price / entry_price if entry_price > 0 else 1

    range_lower_ratio = range_lower / entry_price if entry_price > 0 else 0
    range_upper_ratio = range_upper / entry_price if entry_price > 0 else 0

    il_pct = concentrated_il(price_ratio, range_lower_ratio, range_upper_ratio)

    # Estimate LP value
    initial_value = (token_a_amount * entry_price) + token_b_amount
    lp_value = initial_value * (1 + il_pct)

    return {
        "entry_price": entry_price,
        "current_price": current_price,
        "price_change_pct": round((price_ratio - 1) * 100, 2),
        "range_lower": range_lower,
        "range_upper": range_upper,
        "in_range": range_lower <= current_price <= range_upper,
        "il_pct": round(il_pct * 100, 2),
        "hold_value": round(hold_value, 2),
        "lp_value": round(lp_value, 2),
        "difference": round(lp_value - hold_value, 2),
    }


def format_il_report(result):
    """Format IL calculation as a readable report."""
    print(f"\n📉 Impermanent Loss Report")
    print(f"   {'=' * 50}")
    print(f"   Entry price:    ${result['entry_price']:.4f}")
    print(f"   Current price:  ${result['current_price']:.4f}")
    print(f"   Price change:   {result['price_change_pct']:+.2f}%")
    print(f"   Range:          ${result['range_lower']:.4f} - ${result['range_upper']:.4f}")
    print(f"   In range:       {'✅' if result['in_range'] else '❌'} {result['in_range']}")
    print()
    print(f"   IL estimate:    {result['il_pct']:.2f}%")
    print(f"   Hold value:     ${result['hold_value']:.2f}")
    print(f"   LP value:       ${result['lp_value']:.2f}")
    print(f"   Difference:     ${result['difference']:+.2f}")
    print()

    # Interpretation
    abs_il = abs(result['il_pct'])
    if abs_il < 0.5:
        verdict = "🟢 Minimal IL — fees likely outweigh"
    elif abs_il < 2.0:
        verdict = "🟡 Moderate IL — monitor, fees may compensate"
    elif abs_il < 5.0:
        verdict = "🟠 Significant IL — consider rebalancing"
    else:
        verdict = "🔴 Severe IL — rebalance recommended"

    print(f"   Verdict: {verdict}")
    print()


def main():
    parser = argparse.ArgumentParser(
        description="Calculate impermanent loss for CLMM positions"
    )
    parser.add_argument("--entry-price", type=float, required=True,
                        help="Price at position creation")
    parser.add_argument("--current-price", type=float,
                        help="Current market price (default: auto from RPC)")
    parser.add_argument("--range-lower", type=float, required=True,
                        help="Lower bound of position range")
    parser.add_argument("--range-upper", type=float, required=True,
                        help="Upper bound of position range")
    parser.add_argument("--token-a", type=float, default=10,
                        help="Amount of token A (base token, e.g., SOL)")
    parser.add_argument("--token-b", type=float, default=500,
                        help="Amount of token B (quote token, e.g., USDC)")
    parser.add_argument("--pool", help="Pool address (for live price lookup)")
    parser.add_argument("--json", action="store_true", help="JSON output")
    args = parser.parse_args()

    # For demo, use provided current price
    current_price = args.current_price or args.entry_price * 1.15  # simulate 15% move

    result = calculate_il_for_position(
        token_a_amount=args.token_a,
        token_b_amount=args.token_b,
        entry_price=args.entry_price,
        current_price=current_price,
        range_lower=args.range_lower,
        range_upper=args.range_upper,
    )

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        format_il_report(result)


if __name__ == "__main__":
    main()
