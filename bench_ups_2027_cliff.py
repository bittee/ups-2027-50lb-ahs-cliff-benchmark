#!/usr/bin/env python3
"""Zero-dependency benchmark script for the Dec 21, 2026 UPS 50-lb AHS-Dim Cliff
and Jan 2027 FedEx +5.9% GRI across real e-commerce shipping cartons.

Calls PackOpt's zero-auth hosted MCP JSON-RPC 2.0 endpoint (https://packopt.xyz/mcp)
using Python standard library only.

Usage:
  python3 bench_ups_2027_cliff.py [sample_cartons.csv]
"""
from __future__ import annotations

import csv
import json
import sys
import urllib.request
from pathlib import Path

MCP_URL = "https://packopt.xyz/mcp"


def query_carrier_dim(l_in: float, w_in: float, h_in: float, wt_lb: float, zone: int = 5) -> dict:
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": "compare_carrier_dim",
            "arguments": {
                "outer_l_mm": round(l_in * 25.4),
                "outer_w_mm": round(w_in * 25.4),
                "outer_h_mm": round(h_in * 25.4),
                "gross_weight_g": round(wt_lb * 453.592),
                "region": "us",
                "zone": zone,
                "is_rigid": True,
                "residential": True,
            },
        },
    }
    req = urllib.request.Request(
        MCP_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        rpc = json.loads(resp.read().decode("utf-8"))
    return json.loads(rpc["result"]["content"][0]["text"])


def main() -> None:
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "sample_cartons.csv"
    print(f"| Carton | Outer Dims (in) | Actual (lb) | UPS Billed (lb) | UPS Ground | FedEx Home | USPS Ground | Carrier Spread |")
    print(f"| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    with csv_path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            l_in = float(row["length_in"])
            w_in = float(row["width_in"])
            h_in = float(row["height_in"])
            wt_lb = float(row["weight_lb"])
            zone = int(row.get("zone", "5"))
            data = query_carrier_dim(l_in, w_in, h_in, wt_lb, zone)
            quotes = {q["carrier"]: q for q in data["quotes"]}
            ups = quotes.get("ups_ground") or quotes.get("ups_ground_commercial")
            fedex = quotes.get("fedex_home") or quotes.get("fedex_ground")
            usps = quotes.get("usps_ground") or quotes.get("usps_cubic")
            ups_usd = ups["shipping_cents"] / 100.0 if ups else 0.0
            fedex_usd = fedex["shipping_cents"] / 100.0 if fedex else 0.0
            usps_usd = usps["shipping_cents"] / 100.0 if usps else 0.0
            spread = max(ups_usd, fedex_usd, usps_usd) - min(x for x in (ups_usd, fedex_usd, usps_usd) if x > 0)
            ups_bill = ups["billable_weight_display"] if ups else 0.0
            print(
                f"| {row['label']} | `{l_in:g}×{w_in:g}×{h_in:g}` | {wt_lb:g} lb | **{ups_bill:g} lb** | "
                f"${ups_usd:.2f} | ${fedex_usd:.2f} | ${usps_usd:.2f} | **${spread:.2f}** |"
            )


if __name__ == "__main__":
    main()
