#!/usr/bin/env python3
"""FedEx Jan 18, 2027 & UPS Dec 21, 2026 50-lb AHS-Dim / Cubic Cliff Auditor.

Zero-dependency Python 3.9+ CLI with three modes:
  1. --offline              Pure local geometric screener (zero network calls)
                            checking UPS/FedEx 2027 AHS-Dim & 10,368 in^3 cliffs
                            and USPS Cubic <= 0.50 cu ft eligibility.
  2. (default)              Live multi-carrier split-carton arbitrage & 3PL
                            discount sensitivity via https://packopt.xyz/api/v1/pack.
  3. --csv <orders.csv>     Live multi-order batch audit via https://packopt.xyz/mcp
                            (`audit_order_batch`) estimating annualized savings.

Usage:
  python3 fedex_jan18_cubic_cliff_audit.py --offline sample_cartons.csv
  python3 fedex_jan18_cubic_cliff_audit.py --discount 35 --zone 5
  python3 fedex_jan18_cubic_cliff_audit.py --csv sample_orders_2027_cliff.csv --volume 5000
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import urllib.request
from pathlib import Path

PACK_API_URL = "https://packopt.xyz/api/v1/pack"
MCP_URL = "https://packopt.xyz/mcp"

# Three realistic multi-item US e-commerce orders vulnerable to the 2027 50-lb AHS cliff
DEFAULT_SPLIT_ORDERS = [
    {
        "label": "Blender + 2 Glass Pitchers",
        "order": {
            "order_id": "CLIFF-KITCHEN-1",
            "items": [
                {"sku": "BLENDER-PRO", "name": "Countertop Blender", "length_mm": 406, "width_mm": 305, "height_mm": 279, "weight_g": 2722, "quantity": 1},
                {"sku": "GLASS-PITCHER", "name": "Glass Pitcher", "length_mm": 279, "width_mm": 203, "height_mm": 203, "weight_g": 1247, "quantity": 2},
            ],
        },
    },
    {
        "label": "2 Yoga Mats + 2 Cork Blocks",
        "order": {
            "order_id": "CLIFF-FITNESS-2",
            "items": [
                {"sku": "YOGA-MAT-26", "name": "Yoga Mat 26in", "length_mm": 660, "width_mm": 152, "height_mm": 152, "weight_g": 1361, "quantity": 2},
                {"sku": "CORK-BLOCK", "name": "Cork Yoga Block", "length_mm": 229, "width_mm": 152, "height_mm": 102, "weight_g": 737, "quantity": 2},
            ],
        },
    },
    {
        "label": "Air Purifier + HEPA 2-Pack",
        "order": {
            "order_id": "CLIFF-HOME-3",
            "items": [
                {"sku": "AIR-PURIFIER", "name": "Room Air Purifier", "length_mm": 483, "width_mm": 381, "height_mm": 381, "weight_g": 4990, "quantity": 1},
                {"sku": "HEPA-FILTER-2PK", "name": "HEPA Filter Pack", "length_mm": 381, "width_mm": 305, "height_mm": 102, "weight_g": 907, "quantity": 1},
            ],
        },
    },
]


def post_json(url: str, payload: dict) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        },
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


DEFAULT_SAMPLE_CARTONS = [
    {"label": "Long Golf/Curtain Box", "length_in": "50", "width_in": "10", "height_in": "10", "weight_lb": "14.0", "zone": "5"},
    {"label": "Ski/Pole Tube", "length_in": "49", "width_in": "8", "height_in": "8", "weight_lb": "9.0", "zone": "5"},
    {"label": "Wide Apparel/Mirror Box", "length_in": "34", "width_in": "31", "height_in": "8", "weight_lb": "12.0", "zone": "5"},
    {"label": "Bulky L+G > 105 in Box", "length_in": "36", "width_in": "22", "height_in": "16", "weight_lb": "18.0", "zone": "5"},
    {"label": "Classic DIM-139 Trap", "length_in": "16.25", "width_in": "12.25", "height_in": "10.25", "weight_lb": "4.5", "zone": "5"},
    {"label": "Right-Sized Compact Carton", "length_in": "12.3", "width_in": "8.3", "height_in": "9.5", "weight_lb": "4.5", "zone": "5"},
]


def run_offline_screener(cartons_csv: Path) -> None:
    print("# Offline 2027 UPS (Dec 21) & FedEx (Jan 18) AHS-Dim / Cubic Cliff Screener ($0, 0 network calls)\n")
    print("| Carton | Outer (in) | Cubic (in³) | L+G (in) | Actual (lb) | DIM-139 (lb) | 2027 Cliff Triggers |")
    print("| --- | --- | ---: | ---: | ---: | ---: | --- |")
    if cartons_csv.exists():
        with cartons_csv.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    else:
        rows = DEFAULT_SAMPLE_CARTONS
    for row in rows:
        dims = sorted([float(row["length_in"]), float(row["width_in"]), float(row["height_in"])], reverse=True)
        l_in, w_in, h_in = dims
        wt_lb = float(row["weight_lb"])
        cubic_in3 = l_in * w_in * h_in
        lg = l_in + 2.0 * (w_in + h_in)
        dim_lb = math.ceil(cubic_in3 / 139.0)
        flags: list[str] = []
        if l_in > 48.0:
            flags.append("AHS-Dim L>48\" (50 lb min)")
        if w_in > 30.0:
            flags.append("AHS-Dim 2nd>30\" (50 lb min)")
        if lg > 105.0:
            flags.append("AHS-Dim L+G>105\" (50 lb min)")
        if cubic_in3 > 10368.0:
            flags.append("FedEx/UPS Cubic >10,368 in³")
        elif cubic_in3 / 1728.0 <= 1.00 and l_in <= 18.0 and wt_lb <= 20.0:
            tier = math.ceil((cubic_in3 / 1728.0) * 10.0) / 10.0
            flags.append(f"USPS GA Cubic eligible (Tier {tier:.1f})")
        if not flags:
            flags.append("Standard DIM-139")
        print(
            f"| {row['label']} | `{l_in:g}×{w_in:g}×{h_in:g}` | {cubic_in3:,.0f} | {lg:.1f} | "
            f"{wt_lb:g} | {dim_lb} | {'; '.join(flags)} |"
        )


def solve_order(order: dict, discount_pct: int, zone: int) -> dict:
    res = post_json(
        PACK_API_URL,
        {
            "region": "us",
            "zone": zone,
            "carrier_discount_pct": int(discount_pct),
            "order": order,
        },
    )
    inv = res.get("invariants", {})
    if not inv.get("all_passed", False):
        raise RuntimeError(f"Invariant failure on {order.get('order_id')}: {inv}")
    return res


def run_split_arbitrage(discount_pct: int, zone: int) -> None:
    print(f"# Live 3D Split-Carton Arbitrage Check (Zone {zone} · Carrier Discount {discount_pct}% · https://packopt.xyz/api/v1/pack)\n")
    print("| Order | Optimal Box(es) | Split? | Best Carrier | Baseline | Optimal | Net Savings | Solver |")
    print("| --- | --- | :---: | --- | ---: | ---: | ---: | ---: |")
    for item in DEFAULT_SPLIT_ORDERS:
        res = solve_order(item["order"], discount_pct, zone)
        boxes = res["optimal_boxes"]
        box_codes = " + ".join(b["carton"]["code"] for b in boxes)
        best_carrier = boxes[0]["best_quote"]["carrier_name"] if boxes else "-"
        base_cents = res["baseline_costs"]["total_landed_cents"]
        opt_cents = res["optimal_costs"]["total_landed_cents"]
        sav_cents = res["net_savings_cents"]
        sav_pct = res.get("net_savings_pct", 0.0)
        print(
            f"| {item['label']} | `{box_codes}` | {'YES' if res['split_arbitrage_used'] else 'no'} | "
            f"{best_carrier} | ${base_cents/100:.2f} | ${opt_cents/100:.2f} | **${sav_cents/100:.2f} ({sav_pct:.1f}%)** | {res['solver_time_us']} µs |"
        )


def run_csv_batch_audit(csv_path: Path, discount_pct: int, zone: int, monthly_volume: int) -> None:
    orders_map: dict[str, list[dict]] = {}
    with csv_path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            oid = row["order_id"].strip()
            orders_map.setdefault(oid, []).append(
                {
                    "sku": row["sku"].strip(),
                    "name": row["sku"].strip(),
                    "length_mm": round(float(row["length_in"]) * 25.4),
                    "width_mm": round(float(row["width_in"]) * 25.4),
                    "height_mm": round(float(row["height_in"]) * 25.4),
                    "weight_g": round(float(row["weight_oz"]) * 28.3495),
                    "quantity": int(row.get("qty", "1")),
                }
            )

    print(f"# Live Order CSV 3D Audit (`{csv_path.name}` · Zone {zone} · Discount {discount_pct}% · scaled to {monthly_volume:,}/mo)\n")
    print("| Order ID | Optimal Box(es) | Split? | Baseline | Optimal | Net Savings | Solver |")
    print("| --- | --- | :---: | ---: | ---: | ---: | ---: |")
    tot_base = 0
    tot_opt = 0
    tot_sav = 0
    splits = 0
    solved = 0
    for oid, items in orders_map.items():
        res = solve_order({"order_id": oid, "items": items}, discount_pct, zone)
        solved += 1
        boxes = res["optimal_boxes"]
        box_codes = " + ".join(b["carton"]["code"] for b in boxes)
        base_c = res["baseline_costs"]["total_landed_cents"]
        opt_c = res["optimal_costs"]["total_landed_cents"]
        sav_c = res["net_savings_cents"]
        tot_base += base_c
        tot_opt += opt_c
        tot_sav += sav_c
        if res["split_arbitrage_used"]:
            splits += 1
        print(
            f"| `{oid}` | `{box_codes}` | {'YES' if res['split_arbitrage_used'] else 'no'} | "
            f"${base_c/100:.2f} | ${opt_c/100:.2f} | **${sav_c/100:.2f}** | {res['solver_time_us']} µs |"
        )

    mean_sav = tot_sav / max(solved, 1)
    sav_pct = (tot_sav / tot_base * 100.0) if tot_base > 0 else 0.0
    annual_usd = (mean_sav / 100.0) * monthly_volume * 12.0
    print(f"\n- Orders solved & 11/11 invariants passed: **{solved}/{len(orders_map)}** (split wins: **{splits}**)")
    print(f"- Mean net savings / order: **${mean_sav/100:.2f}** (**{sav_pct:.1f}%** vs baseline)")
    print(f"- Projected annualized net savings (@ {monthly_volume:,} orders/mo): **${annual_usd:,.2f}/yr**")


def main() -> None:
    ap = argparse.ArgumentParser(description="FedEx Jan 18, 2027 & UPS Dec 21, 2026 AHS-Dim / Cubic Cliff Auditor")
    ap.add_argument("--offline", metavar="CARTONS_CSV", nargs="?", const="sample_cartons.csv", help="Run zero-network geometric cliff screener")
    ap.add_argument("--csv", metavar="ORDERS_CSV", help="Run live per-order 3D CSV audit via PackOpt API")
    ap.add_argument("--discount", type=int, default=35, help="Negotiated UPS/FedEx discount percentage 0..80 (default: 35)")
    ap.add_argument("--zone", type=int, default=5, help="US shipping zone 2..8 (default: 5)")
    ap.add_argument("--volume", type=int, default=5000, help="Monthly order volume for CSV annualization (default: 5000)")
    args = ap.parse_args()

    here = Path(__file__).parent
    if args.offline:
        p = Path(args.offline)
        if not p.exists():
            p = here / args.offline
        run_offline_screener(p)
    elif args.csv:
        p = Path(args.csv)
        if not p.exists():
            p = here / args.csv
        run_csv_batch_audit(p, args.discount, args.zone, args.volume)
    else:
        run_split_arbitrage(args.discount, args.zone)


if __name__ == "__main__":
    main()
