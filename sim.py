#!/usr/bin/env python3
"""Local replica of bars-replay/v1 economics for parameter tournaments.

Mirrors main.py decision logic exactly; fills at next bar open with
5bps adverse slippage, 10bps fee. Calibrated against official grade-local
dev numbers (fast TP 3.6 -> +1074.59, 3.45 -> +1104.72, 3.3 -> +1099.48).
"""
import gzip, json, os, statistics, itertools, sys

KIT = os.path.expanduser(
    "~/workspace/makefun-kit-sol-hourly-free/"
    "u-kestrel-forge-free-solana-hourly-51dd9972-kit")
SYMS = ["FARTCOIN", "JITOSOL", "POPCAT", "RAY", "SOL", "WETH", "WIF"]
BARS = {}
for s in SYMS:
    with gzip.open(f"{KIT}/dataset/bars/{s}.ndjson.gz", "rt") as f:
        BARS[s] = [json.loads(l) for l in f]
N = len(BARS[SYMS[0]])  # 136
FEE = 0.0010
SLIP = 0.0005

BASE = dict(
    seat=0.249, probe_frac=0.05, probe_bar=60, probe_min=12, probe_n=3,
    max_hold=28, cooldown=1, trail_arm=0.04, trail_gb=0.008,
    deep_lb=24, deep_trig=-0.055, deep_tp=0.030, deep_stop=-0.030,
    fast_lb=8, fast_trig=-0.030, fast_tp=0.0345, fast_stop=-0.060,
    mom_lb=12, mom_trig=0.045, mom_tp=0.015, mom_stop=-0.030, mom_hold=14,
    probe_tp=0.030, probe_stop=-0.030,
)

def run(p, start=64, length=72):
    """Trading window [start, start+length); history before start is warmup.
    Decisions on bar seq fill at seq+1 open; positions left at window end
    flatten at last bar close (less fee+slippage)."""
    end = start + length  # exclusive decision seq bound: start..end-1
    cash = 10000.0
    pos = {}      # sym -> dict(qty, tier, entry_price, entry_seq, peak)
    pending = []  # (fill_seq, side, sym, tier, notional_or_None, decided_seq)
    cooldown_until = {}
    orders_sent = 0
    trades = 0
    peak_eq = 10000.0
    max_dd = 0.0

    def close(sym, seq): return float(BARS[sym][seq]["c"])
    def ret(sym, lb, seq):
        if seq - lb < start: return None
        return close(sym, seq) / close(sym, seq - lb) - 1.0

    tiers = {
        "deep": (p["deep_tp"], p["deep_stop"], p["max_hold"]),
        "fast": (p["fast_tp"], p["fast_stop"], p["max_hold"]),
        "momentum": (p["mom_tp"], p["mom_stop"], p["mom_hold"]),
        "probe": (p["probe_tp"], p["probe_stop"], p["max_hold"]),
    }

    for seq in range(start, end):
        # fills landing at this bar's open
        still = []
        for (fseq, side, sym, tier, notional, dseq) in pending:
            if fseq != seq:
                still.append((fseq, side, sym, tier, notional, dseq)); continue
            op = float(BARS[sym][seq]["o"])
            depth = [float(d)/1e6 for d in BARS[sym][seq].get("o_depth",[])]
            if side == "buy":
                impact = sum(notional/d for d in depth)
                price = op * (1 + SLIP) * (1 + impact)
                qty = notional / price
                cash -= notional * (1 + FEE)
                pos[sym] = dict(qty=qty, tier=tier, entry=price,
                                entry_seq=seq, peak=price)
            else:
                qty = pos.pop(sym)["qty"]
                amt = qty * op
                impact = sum(amt/d for d in depth)
                price = op * (1 - SLIP) / (1 + impact)
                cash += qty * price * (1 - FEE)
                trades += 1
                cooldown_until[sym] = max(cooldown_until.get(sym, -1),
                                          dseq + p["cooldown"])
        pending = still
        pending_sell = {x[2] for x in pending if x[1] == "sell"}
        pending_buy = {x[2] for x in pending if x[1] == "buy"}

        equity = cash + sum(v["qty"] * close(s, seq) for s, v in pos.items())
        peak_eq = max(peak_eq, equity)
        max_dd = max(max_dd, 1 - equity / peak_eq)

        orders = []
        # exits (only if a fill bar exists inside window; else flatten)
        if seq + 1 < end:
            for sym in SYMS:
                v = pos.get(sym)
                if v is None or sym in pending_sell: continue
                high = float(BARS[sym][seq]["h"])
                v["peak"] = max(v["peak"], high)
                tp, stop, mh = tiers[v["tier"]]
                r = close(sym, seq) / v["entry"] - 1.0
                trailing = (v["peak"] / v["entry"] - 1.0 >= p["trail_arm"]
                            and close(sym, seq) <= v["peak"] * (1 - p["trail_gb"]))
                if r >= tp or r <= stop or trailing or seq - v["entry_seq"] >= mh:
                    orders.append(("sell", sym, v["tier"], None))
                    pending_sell.add(sym)
        # entries
        seat = equity * p["seat"]
        cash_avail = cash - sum(x[4] * (1 + FEE) for x in pending if x[1] == "buy")
        room = 10 - len(pos) - len(pending_buy)
        def buyable(sym):
            return (sym not in pos and sym not in pending_sell
                    and sym not in pending_buy
                    and seq > cooldown_until.get(sym, -1))
        def place(sym, tier, notional):
            nonlocal cash_avail, room
            if room <= 0 or notional * (1 + FEE) > cash_avail or seq + 1 >= end:
                return False
            orders.append(("buy", sym, tier, notional))
            pending_buy.add(sym); cash_avail -= notional * (1 + FEE); room -= 1
            return True

        bought = set()
        if seq - start == p["probe_bar"] and orders_sent + len(orders) < p["probe_min"]:
            ranked = sorted((-ret(s, 12, seq), s) for s in SYMS
                            if buyable(s) and ret(s, 12, seq) is not None)
            for _, sym in ranked[:p["probe_n"]]:
                if place(sym, "probe", equity * p["probe_frac"]):
                    bought.add(sym)
        dips = []
        for sym in SYMS:
            if sym in bought or not buyable(sym): continue
            rd = ret(sym, p["deep_lb"], seq)
            if rd is not None and rd <= p["deep_trig"]:
                dips.append((0, rd, sym, "deep")); continue
            rf = ret(sym, p["fast_lb"], seq)
            if rf is not None and rf <= p["fast_trig"]:
                dips.append((1, rf, sym, "fast"))
        dips.sort()
        for _, _, sym, tier in dips:
            if cash_avail < seat * (1 + FEE): break
            if place(sym, tier, seat): bought.add(sym)
        if cash_avail >= seat * (1 + FEE):
            movers = sorted((-ret(s, p["mom_lb"], seq), s) for s in SYMS
                            if s not in bought and buyable(s)
                            and ret(s, p["mom_lb"], seq) is not None
                            and ret(s, p["mom_lb"], seq) >= p["mom_trig"])
            for _, sym in movers:
                if cash_avail < seat * (1 + FEE): break
                if place(sym, "momentum", seat): bought.add(sym)

        for side, sym, tier, notional in orders[:16]:
            pending.append((seq + 1, side, sym, tier, notional, seq))
            orders_sent += 1

    # flatten at last bar close
    last = end - 1
    for sym, v in list(pos.items()):
        depth = [float(d)/1e6 for d in BARS[sym][last].get("c_depth",[])]
        amt = v["qty"] * close(sym, last)
        impact = sum(amt/d for d in depth)
        price = close(sym, last) * (1 - SLIP) / (1 + impact)
        cash += v["qty"] * price * (1 - FEE)
        trades += 1
    return cash - 10000.0, trades, max_dd

def evaluate(p, label=""):
    dev, trades, dd = run(p, 0, 136)
    # rolling 72h windows: starts 24..64 step 4 (history >=24 bars for deep lb)
    roll = [run(p, s, 72)[0] for s in range(0, 65, 4)]
    roll1 = [run(p, s, 72)[0] for s in range(0, 65, 2)]
    return dict(label=label, dev=dev, trades=trades, dd=dd,
                roll_med=statistics.median(roll), roll_worst=min(roll),
                roll_med2=statistics.median(roll1), roll_worst2=min(roll1),
                roll_pos=sum(1 for x in roll if x > 0), roll_n=len(roll))

if __name__ == "__main__":
    for tp in (0.036, 0.0345, 0.033, 0.030):
        p = dict(BASE, fast_tp=tp)
        print(f"fast_tp={tp}: dev={run(p)[0]:+.2f} trades={run(p)[1]}")
    print(evaluate(BASE, "e3-shipped"))
    print(evaluate(dict(BASE, fast_tp=0.036), "tournament-spec"))
