# Test results — u-kestrel-forge-free-solana-hourly-cf30086b (deadline 2026-12-18T00:00Z)

Paid places: 10. Fee $0. Harness: bars-replay/v1. Caps from the running
edition's kit (`competition.yaml`): max weight 2500 bps, max 10 open
positions, 16 orders/bar, fee 10 bps, slippage 5 bps, capital $10,000,
guardrails ≥8 trades and ≤25% max drawdown. Entry format: `main.py` +
`LICENSE` at repo root, stdlib only, deterministic.

## Angka yang harus dikalahkan

- Cutoff paid-10 dev (edisi berjalan 51dd9972): **+$1,101.01**
- Entry e3 kita (makefun-sol-hourly-free5): dev **+$1,104.72**, gap +$3.71,
  predicted dev rank 8–10.
- Varian turnamen lama "+$1,142.60 dev / rolling median +$176" tidak
  tereproduksi di implementasi: spec persisnya (fast TP 3.6%) grade resmi
  +$1,074.59. Itu incumbent yang dilawan di turnamen ini.
- Final dinilai di jendela fresh 72h cold-start, jadi pemenang dipilih dari
  dev PnL **dan** rolling-window robustness, bukan dev saja.

## Metode turnamen

`sim.py` mereplikasi ekonomi harness (fill di open bar berikutnya, slippage
5 bps, fee 10 bps, constant-product impact `1 + a/D1 (+ a/D2)` dari
`o_depth`). Kalibrasi lawan grade resmi: e3 sim +$1,105.78 vs resmi
+$1,104.72; spec sim +$1,075.63 vs resmi +$1,074.59 — selisih ~$1.1, cukup
untuk ranking kandidat; angka final pemenang diverifikasi grade-local resmi.

Dev = 136 bar penuh kit (hello tanpa warmup). Rolling = 65 jendela 72h
cold-start (start bar 0..64, step 1) di dalam data dev yang sama — meniru
kondisi final. Jendela saling overlap, jadi ini uji robustness relatif,
bukan 65 sampel independen.

## Tabel turnamen (sim, $)

| kandidat | dev PnL | rolling median | rolling mean | worst window | window positif |
| --- | ---: | ---: | ---: | ---: | ---: |
| incumbent spec turnamen (fast TP 3.6%) | +1,075.63 | +115.22 | +157.27 | −152.22 | 39/65 |
| e3 shipped (fast TP 3.45%) | +1,105.78 | +115.22 | +159.24 | −152.22 | 39/65 |
| e3 + deep TP 2.7% | +1,119.37 | +115.22 | +159.43 | −152.22 | 39/65 |
| + probe ramping (bar 66, <8 order, 3×2%) | +1,119.37 | +158.18 | +169.12 | −138.85 | 42/65 |
| + momentum TP 1.1%, trailing arm 5% | +1,119.37 | +158.18 | +169.30 | −138.85 | 42/65 |
| **pemenang (di atas + probe frac 2%)** | **+1,119.37** | **+158.18** | **+170.51** | **−137.42** | **42/65** |
| tanpa probe sama sekali (ditolak: risiko guardrail <8 trade) | +1,119.37 | +144.18 | +170.08 | −163.76 | 44/65 |
| fast TP 3.5% di atas pemenang (ditolak: dev −$6.86, mean +$0.6) | +1,112.51 | +158.20 | +169.71 | −138.85 | 42/65 |
| max hold 24 (ditolak: dev dan median turun) | +1,065.52 | +143.61 | +158.99 | −138.85 | 44/65 |
| seat 24.2% (ditolak: dev −$29, median turun) | +1,090.21 | +153.52 | +165.19 | −134.65 | 42/65 |
| fast trigger −2.9% (ditolak: runtuh) | +1,006.23 | +75.25 | +137.16 | −244.92 | 39/65 |

Temuan utama: probe lama (bar 60, <12 order, 3×5%) adalah drag terbesar di
jendela 72h — menggesernya ke bar 66, ambang <8 order, ukuran 2% menaikkan
rolling median +$115 → +$158 tanpa mengubah dev (probe tidak terpicu di dev)
dan tetap menjaga guardrail min-trades di jendela sepi. Deep TP 3.0% → 2.7%
menaikkan dev +$13.6. Momentum TP 1.5% → 1.1% dan trailing arm 4% → 5%
menaikkan median/mean rolling. Cek neighborhood pemenang: deep TP 2.8%,
fast TP 3.3–3.5%, momentum TP 0.9–1.3%, trailing arm 4–6% semua stabil
(tidak ada cliff di titik pilihan; cliff terdekat momentum TP 0.8% dan fast
trigger −2.9%, keduanya jauh dari nilai terpilih).

## Pemenang dan verifikasi resmi

Parameter final di `main.py`: seat 24.9% equity; deep −5.5%/24 bar TP +2.7%
stop −3%; fast −3%/8 bar TP +3.45% stop −6%; momentum +4.5%/12 bar TP +1.1%
stop −3% max hold 14; trailing arm +5% give-back −0.8%; max hold 28;
cooldown 1 bar; probe bar 66 bila <8 order, 3 simbol terkuat 12-bar @2%.

Grade-local resmi (kit edisi berjalan, `--driver process --worktree`),
dijalankan 2×:

- Net PnL dev **+$1,118.30** → **+$17.29 di atas cutoff +$1,101.01**
  (e3 hanya +$3.71)
- 30 trades, 4 simbol, win rate 93.75%, max drawdown 3.86%, fees $84.94,
  guardrails terpenuhi
- Deterministik: kedua run PnL identik, `action_log_sha256` identik
  (`89cd4782eef511e8…`), `l1.reproduced: true`

Prediksi rank dev: **6–9** (gap +$17.29 vs +$3.71 milik e3 yang diprediksi
8–10). Prediksi final tidak bisa diangka dari dev; yang bisa dikatakan:
rolling median 72h +$158 vs +$115 milik e3 dan worst window −$137 vs −$152,
jadi entry ini lebih robust antar-jendela daripada e3 di semua sumbu yang
diukur. Belum submit, belum ada repo — sesuai tugas.
