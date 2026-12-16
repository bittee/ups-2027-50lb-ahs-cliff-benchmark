# Dec 21, 2026 UPS 50-lb AHS-Dim Cliff & 2027 Carrier DIM Benchmark

Reproducible, zero-dependency Python benchmark quantifying the **December 21, 2026 UPS** (and **January 18, 2027 FedEx**) **40 lb → 50 lb Additional Handling-Dimension (AHS-Dim) minimum billable weight hike** + **+5.9% GRI** across real e-commerce & 3PL shipping cartons.

- **Interactive Browser Calculator (No Login):** [2027 UPS 50-lb AHS-Dim Calculator](https://packopt.xyz/calculators/ups-ahs-2027)
- **Check 1–5 Stock Cartons or Upload Order CSV:** [PackOpt Box-Fleet Exposure Audit](https://packopt.xyz/carton-audit)
- **EU PPWR Art. 24 (≤50% Empty-Space) Calculator:** [EU PPWR Compliance Screener](https://packopt.xyz/calculators/eu-ppwr)
- **48-Second Live Product Walkthrough:** [packopt.xyz/demo-walkthrough/](https://packopt.xyz/demo-walkthrough/)
- **Remote MCP Server (8 Live Tools, Zero-Auth Sandbox):** [`bittee/packopt-mcp`](https://github.com/bittee/packopt-mcp)

---

## What Changes on Dec 21, 2026 (UPS) & Jan 2027 (FedEx)?

Any parcel triggering **Additional Handling — Dimensions (AHS-Dim)** faces a **50 lb minimum billable weight** (up from 40 lb) plus AHS surcharge (`+$39.75` residential/zone 5 retail tier) and fuel:
- Longest side **> 48 inches**, OR
- Second-longest side **> 30 inches**, OR
- Length + Girth (`L + 2W + 2H`) **> 105 inches**

Because cartons `> 10,368 in³` already bill `75+ lb` DIM, the **40 → 50 lb cliff specifically punishes long/narrow and awkward cartons under `6,950 in³`** (ski/curtain tubes, light mirrors, home goods, sporting goods, multi-SKU 3PL cartons) where actual weight is only `8–18 lb`!

---

## Verified Live Benchmark (Zone 5 · Residential · Retail 2027 Tariffs)

Generated directly via `python3 bench_ups_2027_cliff.py` against `https://packopt.xyz/mcp` (`compare_carrier_dim`):

| Carton | Outer Dims (in) | Actual (lb) | UPS Billed (lb) | UPS Ground | FedEx Home | USPS Ground | Carrier Spread |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Long Golf/Curtain Box | `50×10×10` | 14 lb | **50 lb** | $134.28 | $135.56 | $86.93 | **$48.63** |
| Ski/Pole Tube | `49×8×8` | 9 lb | **50 lb** | $134.28 | $135.56 | $49.19 | **$86.37** |
| Wide Apparel/Mirror Box | `34×31×8` | 12 lb | **61 lb** | $153.01 | $154.51 | $133.00 | **$21.51** |
| Bulky L+G > 105 in Box | `36×22×16` | 18 lb | **92 lb** | $209.91 | $212.54 | $151.45 | **$61.09** |
| Classic DIM-139 Trap | `16.25×12.25×10.25` | 4.5 lb | **18 lb** | $39.38 | $40.23 | $24.53 | **$15.70** |
| Right-Sized Compact Carton | `12.3×8.3×9.5` | 4.5 lb | **9 lb** | $30.83 | $31.52 | $10.08 | **$21.44** |

Key takeaways:
1. A **9 lb** `49×8×8"` tube jumps to **50 lb minimum billable weight (`$134.28`)** on UPS Ground — an **`$86.37` single-parcel spread** vs. USPS Ground Advantage (`$49.19`).
2. Right-sizing a `16.25×12.25×10.25"` DIM-139 trap down to `12.3×8.3×9.5"` cuts USPS landed cost by **58.9%** (`$24.53 → $10.08`) and UPS by **21.7%** (`$39.38 → $30.83`).
3. For multi-SKU orders, **splitting into two compact cartons** (or hitting USPS Ground Advantage Cubic tiers) frequently beats forcing everything into one AHS-triggered box by `$15–$45/order`.

---

## Reproduce on Your Own Cartons (Zero Dependencies)

```bash
git clone https://github.com/bittee/ups-2027-50lb-ahs-cliff-benchmark.git
cd ups-2027-50lb-ahs-cliff-benchmark
python3 bench_ups_2027_cliff.py sample_cartons.csv
```

Or pass your own CSV (`label,length_in,width_in,height_in,weight_lb,zone`):

```bash
python3 bench_ups_2027_cliff.py my_warehouse_cartons.csv
```

---

## Embed the Pure-Rust 3D Cartonization Engine

Behind these live benchmarks is **PackOpt** (`https://packopt.xyz`) — a deterministic pure-Rust 3D bin-packing, multi-carrier DIM/Cubic rating, Pallet Ti-Hi, and EU PPWR Art. 24 engine (~34 µs median solve across 32,945 real Olist SKUs, 11 runtime physics/accounting invariants, `<50 MB` RAM, zero LLM spend):
- **Free Developer API / MCP:** 100 live solves/mo (`$0/mo`, OpenAPI 3.1 at [`/openapi.json`](https://packopt.xyz/openapi.json))
- **One-Time Box-Fleet CSV Blueprint:** `$49` one-time (order-level assignment CSV + optimal K-box stock plan + 2-page CFO PDF)
- **For 3PLs, WMS & Shipping SaaS Teams:** `$1,500` one-time self-hosted OEM source license (zero per-call royalties) or `$2,500` full asset acquisition — see the live technical data room at **[packopt.xyz/acquire](https://packopt.xyz/acquire)**.

## License
Benchmark script and sample CSV are released under the [MIT License](LICENSE).
