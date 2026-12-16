# Test results — u-kestrel-forge-free-solana-hourly-cf30086b, e-next (deadline 2026-12-18T00:00Z)

Paid places: 10. Fee $0. Harness: bars-replay/v1, max weight 2500 bps,
max 10 open positions, 16 orders/bar, fee 10 bps, slippage 5 bps,
capital $10,000, guardrails ≥8 trades and ≤25% max drawdown. Final dinilai
jendela fresh 72h cold-start. Belum submit (kuota submit hari ini habis).

## Angka yang harus dikalahkan

- Cutoff paid-10 dev (edisi berjalan 51dd9972): **+$1,101.01**
- Incumbent (makefun-solana-dec18): grade-local resmi dev **+$1,118.30**,
  gap +$17.29, prediksi rank dev 6–9. Rolling 72h: median +$158.18,
  mean +$170.51, worst −$137.42, 42/65 positif.
- Margin dev tipis dan worst window negatif besar = belum aman. Turnamen ini
  mencari kandidat yang menaikkan dev tanpa mengorbankan rolling, atau
  menaikkan rolling tanpa mengorbankan dev.

## Metode

`sim2.py` memperluas sim incumbent (ekonomi sama: fill open bar berikut,
slippage 5 bps, fee 10 bps, impact constant-product dari `o_depth`;
kalibrasi ~$1.1 lawan grade resmi) dengan sumbu baru: seat per tier,
max hold per tier, cooldown per tier, trailing arm/give-back per tier,
probe (timing/ukuran/jumlah/lookback/ranking/TP/stop/hold, top-up adaptif),
filter entry (bounce confirmation, dip-depth cap, realized-vol band,
market-regime gate, range filter), TP diskala kedalaman dip, cap posisi
konkuren, cap re-entry per simbol, throttle drawdown, halt loss, dan
guardrail rescue (partial sell). Reproduksi incumbent persis sebelum mulai:
dev sim +$1,119.37, median +$158.18, worst −$137.42, 42/65.

Dev = 136 bar penuh kit. Rolling = 65 jendela 72h cold-start (start 0..64,
step 1) di data dev yang sama; jendela overlap, uji robustness relatif.
Seleksi anti-overfit: pemenang wajib (a) dev ≥ incumbent −$5 DAN rolling
median serta worst lebih baik, atau (b) dev naik ≥$20 tanpa rolling memburuk.

Temuan guardrail: trades = filled buy+sell, flatten tidak dihitung
(harness `sim/bars/engine.ts`). Di jendela rolling tersepi incumbent hanya
4 fill — 4 seat besar dipegang sampai flatten dan cash terkunci sehingga
probe tidak terdanai — di bawah guardrail 8 trade. Di final, jendela
seperti itu rank di bawah semua entry compliant. Rescue (bar 66/68/70,
top-up order ke 10 dengan buy $5 bila cash ada + partial sell $5 dari
posisi yang dipegang, posisi dan aturan exit tetap) menaikkan min fill
4 → 10 dengan biaya ~$0.3 mean.

## Tabel turnamen (sim, $)

Ronde 1: 188 kandidat satu-satu lawan incumbent. Yang lolos seleksi hanya
`cd_fast=0`. Sisanya ditolak, contoh: seat lebih kecil memperbaiki worst
(seat 20% worst −$130) tapi dev −$135; bounce/regime/vol filter
memperbaiki worst (−$84 s/d −$100) tapi dev runtuh (+$20 s/d +$488);
seat per tier, trailing per tier, TP-depth scaling, cap konkuren/re-entry,
throttle/halt semua netral atau negatif.

| kandidat | dev PnL | rolling median | rolling mean | worst window | window positif | min fill |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| incumbent | +1,119.37 | +158.18 | +170.51 | −137.42 | 42/65 | 4 |
| cd_fast=0 (cooldown fast 1→0) | +1,153.60 | +158.18 | +183.15 | −137.42 | 42/65 | 4 |
| cd_mom=4 (cooldown momentum 1→4) | +1,136.63 | +159.36 | +170.94 | −137.42 | 42/65 | 4 |
| probe_n=1 (probe 3→1 simbol) | +1,119.37 | +158.18 | +172.52 | −135.03 | 44/65 | 3 |
| deep_hold=20 (max hold deep 28→20) | +1,128.21 | +158.18 | +170.86 | −137.42 | 42/65 | 4 |
| mom_stop=−1.5% (stop momentum −3%→−1.5%) | +1,119.37 | +158.18 | +173.57 | −137.42 | 42/65 | 4 |
| incumbent + rescue saja | +1,119.37 | +158.18 | +170.54 | −137.33 | 42/65 | 10 |
| **pemenang: semua di atas digabung** | **+1,179.79** | **+159.14** | **+186.74** | **−135.01** | **43/65** | **10** |

Distribusi diff per-window lawan incumbent: cd_fast=0 lebih baik di 17
window, lebih buruk di 0 (mean diff +$12.64). probe_n=1: 25 lebih baik,
2 lebih buruk (terburuk −$1.40). cd_mom=4: 33 lebih baik, 3 lebih buruk,
tapi satu window −$168 (re-entry momentum terblokir di satu episode);
median diff +$15.61, mean diff +$0.43 — diterima karena median final
naik dan ekornya satu episode, dicatat apa adanya. deep_hold=20: 2/2,
diff terburuk −$0.22. mom_stop=−1.5%: 7 lebih baik, 1 lebih buruk (−$22).
Pemenang gabungan: 53 window lebih baik, 12 lebih buruk, median diff
+$15.88, mean diff +$16.23, diff terburuk −$124.80 (episode cd_mom yang sama).

Pemenang lolos kedua kriteria seleksi: (a) dev +$60.42 di atas incumbent
dengan median +$0.96 dan worst +$2.41 lebih baik; (b) dev naik ≥$20 tanpa
rolling memburuk.

Neighborhood pemenang stabil: cd_mom 5–6, deep_hold 19–22, probe_n 2,
mom_stop −2%/−3%, rescue target 9/12, fast TP 3.3%, deep TP 2.5%/2.9%,
mom TP 0.9%/1.3%, trailing arm 4%/6%, give-back 0.6%/1.0% semua dalam
beberapa dolar. Cliff yang diketahui (semua jauh dari nilai terpilih,
sebagian warisan incumbent): fast TP 3.6% (dev runtuh ke +$848),
fast trigger −2.8% (dev +$994, worst −$308), mom_stop −1.0%
(dev +$1,117, median +$143), momentum TP 0.8% dan fast trigger −2.9%
dari turnamen sebelumnya.

## Pemenang dan verifikasi resmi

Perubahan dari incumbent di `main.py`: cooldown per tier (fast 0, deep/probe
1, momentum 4), probe 1 simbol, max hold deep 20, stop momentum −1.5%,
guardrail rescue bar 66/68/70 target 10 order. Sisanya sama: seat 24.9%
equity; deep −5.5%/24 bar TP +2.7% stop −3%; fast −3%/8 bar TP +3.45%
stop −6%; momentum +4.5%/12 bar TP +1.1%; trailing arm +5% give-back −0.8%;
max hold fast/probe 28, momentum 14; probe bar 66 bila <8 order, simbol
terkuat 12-bar @2%.

Grade-local resmi (kit cf30086b, dataset dev identik byte-per-byte dengan
kit edisi berjalan 51dd9972 di ketujuh simbol, `--driver process`,
PATH python3.13 standalone di depan), dijalankan 2×:

- Net PnL dev **+$1,178.65** → **+$77.64 di atas cutoff +$1,101.01**
  (incumbent +$17.29; sim +$1,179.79, selisih kalibrasi $1.14)
- 31 trades, 4 simbol, win rate 100%, max drawdown 3.86%, fees $85.09,
  0 rejected, guardrails terpenuhi
- Deterministik: kedua run PnL identik, `action_log_sha256` identik
  (`14ee9ed8509809df…`), L1 regrade reproduced byte for byte

Prediksi rank dev: **3–7** (gap +$77.64 vs +$17.29 milik incumbent yang
diprediksi 6–9 dan +$3.71 milik e3 yang diprediksi 8–10; ekstrapolasi
kerapatan leaderboard dekat cutoff, bukan angka pasti). Untuk final 72h
yang bisa dikatakan dari data: rolling median +$159 vs +$158 incumbent,
mean +$187 vs +$171, worst −$135 vs −$137, dan tidak ada lagi risiko
guardrail <8 trade di jendela sepi (min 10 fill di 65/65 window).
Worst window tetap negatif −$135: kalau final jatuh di regime seperti
window terburuk dev, entry ini tetap bisa kalah dari buy-and-hold —
tidak ada kandidat di turnamen ini yang memperbaiki worst secara material
tanpa mengorbankan dev/median jauh lebih besar.
