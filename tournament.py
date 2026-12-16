#!/usr/bin/env python3
import itertools, json
from sim import BASE, evaluate

def show(rows, n=25):
    rows = sorted(rows, key=lambda r: -(r["roll_med2"] + 0.25 * r["dev"]))
    for r in rows[:n]:
        print(f"{r['label']:55s} dev={r['dev']:+8.2f} med={r['roll_med2']:+8.2f} "
              f"worst={r['roll_worst2']:+8.2f} pos={r['roll_pos']}/{r['roll_n']} dd={r['dd']:.3f}")
    return rows

rows = []
rows.append(evaluate(dict(BASE, fast_tp=0.036), "incumbent spec fast_tp=3.6"))
rows.append(evaluate(BASE, "e3 shipped fast_tp=3.45"))

# one-at-a-time around e3
grid = {
    "fast_tp": [0.028, 0.030, 0.032, 0.033, 0.034, 0.035, 0.036, 0.038, 0.040],
    "deep_tp": [0.024, 0.027, 0.030, 0.033, 0.036, 0.040],
    "fast_trig": [-0.026, -0.028, -0.030, -0.032, -0.035, -0.040],
    "deep_trig": [-0.045, -0.050, -0.055, -0.060, -0.070],
    "fast_stop": [-0.035, -0.045, -0.060, -0.080, -0.12],
    "deep_stop": [-0.020, -0.030, -0.045, -0.060],
    "max_hold": [16, 20, 24, 28, 36, 48],
    "seat": [0.20, 0.22, 0.235, 0.249],
    "cooldown": [0, 1, 2, 3],
    "trail_arm": [0.03, 0.04, 0.05, 0.99],
    "trail_gb": [0.005, 0.008, 0.012, 0.02],
    "fast_lb": [6, 8, 10, 12],
    "deep_lb": [16, 20, 24, 32, 48],
    "mom_trig": [0.035, 0.045, 0.06, 9.9],
    "probe_bar": [40, 50, 60, 999],
}
for k, vals in grid.items():
    for v in vals:
        if BASE[k] == v: continue
        rows.append(evaluate(dict(BASE, **{k: v}), f"{k}={v}"))
print("== one-at-a-time, composite med+0.25dev ==")
show(rows, 30)
json.dump(rows, open("tourn1.json", "w"), indent=1)
