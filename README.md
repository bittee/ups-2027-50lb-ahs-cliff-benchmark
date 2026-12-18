# Dec 21, 2026 UPS 50-lb AHS-Dim Cliff & 2027 Carrier DIM Benchmark

Reproducible, zero-dependency Python benchmark quantifying the **December 21, 2026 UPS** (and **January 18, 2027 FedEx**) **40 lb → 50 lb Additional Handling-Dimension (AHS-Dim) minimum billable weight hike** + **+5.9% GRI** across real e-commerce & 3PL shipping cartons.

- **Interactive Browser Calculator (No Login):** [2027 UPS 50-lb AHS-Dim Calculator](https://packopt.xyz/calculators/ups-ahs-2027)
- **Check 1–5 Stock Cartons or Upload Order CSV:** [PackOpt Box-Fleet Exposure Audit](https://packopt.xyz/carton-audit)
- **EU PPWR Art. 24 (≤50% Empty-Space) Calculator:** [EU PPWR Compliance Screener](https://packopt.xyz/calculators/eu-ppwr)
- **48-Second Live Product Walkthrough:** [packopt.xyz/demo-walkthrough/](https://packopt.xyz/demo-walkthrough/)
- **Remote MCP Server (8 Live Tools, Zero-Auth Sandbox):** [`bittee/packopt-mcp`](https://github.com/bittee/packopt-mcp)

---

## 1-Line Install & Run (`uvx` / `pip`, Zero Dependencies)

```bash
# Screen cartons offline for UPS Dec 21 & FedEx Jan 18 50-lb AHS-Dim + USPS Cubic cliffs
uvx --from git+https://github.com/bittee/ups-2027-50lb-ahs-cliff-benchmark.git packopt-fedex-cliff --offline

# Or install both CLIs (`packopt-fedex-cliff` and `packopt-ups-cliff`)
pip install git+https://github.com/bittee/ups-2027-50lb-ahs-cliff-benchmark.git
packopt-fedex-cliff --discount 35 --zone 5
```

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

## FedEx Jan 18, 2027 Cubic Cliff + Multi-Order CSV & 3D Split-Carton Auditor (`fedex_jan18_cubic_cliff_audit.py`)

Audit both the **Dec 21, 2026 UPS** and **Jan 18, 2027 FedEx** `> 10,368 in³` / `L > 48"` / `2nd > 30"` / `L+G > 105"` cliffs — offline or live with your negotiated carrier discount (`--discount`):

```bash
# 1. Pure offline geometric cliff & USPS Cubic screener ($0, zero network calls)
python3 fedex_jan18_cubic_cliff_audit.py --offline sample_cartons.csv

# 2. Live 3D split-carton arbitrage check at a 35% negotiated 3PL UPS/FedEx discount
python3 fedex_jan18_cubic_cliff_audit.py --discount 35 --zone 5

# 3. Live per-order 3D CSV audit with 11/11 physics/accounting invariants
python3 fedex_jan18_cubic_cliff_audit.py --csv sample_orders_2027_cliff.csv --discount 35 --zone 5 --volume 5000
```

Verified live sample output on `sample_orders_2027_cliff.csv` (12 orders, Zone 5, 35% negotiated discount):
- **12/12 orders solved & 11/11 invariants passed** (`38–254 µs` per order)
- `ORD-2027-02` (Blender + 2 Glass Pitchers): 3-box split arbitrage saves **$10.91 (14.7% net)** in `247 µs`
- `ORD-2027-04` (4× Ceramic Mugs): right-sized to `US-121208` saves **$10.14 (48.4% net)** in `106 µs`
- `ORD-2027-12` (Espresso Grinder + Tamp Station): right-sized to `US-181410` saves **$19.86 (43.1% net)** in `69 µs`
- **Mean net savings:** **$3.42/order** (**$205,200/yr** projected at `5,000` orders/mo)

---

## Embed the Pure-Rust 3D Cartonization Engine

Behind these live benchmarks is **PackOpt** (`https://packopt.xyz`) — a deterministic pure-Rust 3D bin-packing, multi-carrier DIM/Cubic rating, Pallet Ti-Hi, and EU PPWR Art. 24 engine (**1,297,288 real-SKU orders / 972,681 3D solves verified on 32,945 measured Kaggle Olist SKUs in 17.68 s with `0` invariant failures, `98 MB` peak RSS, `375K–602K` unmodified real Olist orders/sec, and `$8.86M` / `17.43%` net savings across 1,000,000 multi-item US baskets**; see [Live Benchmarks](https://packopt.xyz/benchmarks/2027-parcel-cartonization)):
- **Free Developer API / MCP:** 100 live solves/mo (`$0/mo`, OpenAPI 3.1 at [`/openapi.json`](https://packopt.xyz/openapi.json))
- **One-Time Box-Fleet CSV Blueprint:** `$49` one-time (order-level assignment CSV + optimal K-box stock plan + 2-page CFO PDF)
- **For 3PLs, WMS & Shipping SaaS Teams:** `$1,500` one-time self-hosted OEM source license (zero per-call royalties) or `$2,500` full asset acquisition — see the live technical data room at **[packopt.xyz/acquire](https://packopt.xyz/acquire)**.

## License
Benchmark script and sample CSV are released under the [MIT License](LICENSE).
