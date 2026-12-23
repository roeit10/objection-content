#!/usr/bin/env python3
"""How many pieces of content each belief gets - proportional to how often its objection came up.

So the calendar follows the numbers from the calls, not a feeling. A real reason ("price, but really trust")
is counted toward the real category. Only "pattern" objections (3+ conversations) get a share.

Usage: python3 plan_mix.py <ranking.json> --weeks 4 --per-week 3 [--paid]
Prints the allocation and writes mix.json next to ranking.json.
"""
import argparse, json, math
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("ranking"); ap.add_argument("--weeks", type=int, default=4); ap.add_argument("--per-week", type=int, default=3)
a = ap.parse_args()
r = json.loads(Path(a.ranking).read_text(encoding="utf-8"))
n = r["n_conversations"]

# weight = conversations where this is the surface objection, minus those whose real reason is elsewhere,
# plus conversations where it is the real reason behind another objection
weight = {}
for row in r["ranking"]:
    if row["status"] != "pattern" or row["category"] == "אחר":
        continue
    moved = sum(row.get("real_reason", {}).values())
    weight[row["category"]] = weight.get(row["category"], 0) + row["conversations"] - moved
    for cat, k in row.get("real_reason", {}).items():
        weight[cat] = weight.get(cat, 0) + k
weight = {k: v for k, v in weight.items() if v > 0}
total_slots = a.weeks * a.per_week
tot = sum(weight.values())
alloc = {k: max(1, math.floor(total_slots * v / tot)) for k, v in weight.items()}
# hand out what is left by largest remainder
left = total_slots - sum(alloc.values())
for k in sorted(weight, key=lambda k: -(total_slots * weight[k] / tot - math.floor(total_slots * weight[k] / tot))):
    if left <= 0:
        break
    alloc[k] += 1; left -= 1
while sum(alloc.values()) > total_slots:  # min-1 rule can overshoot
    k = min(alloc, key=lambda k: (weight[k], -alloc[k])); alloc[k] -= 1

order = sorted(alloc, key=lambda k: -weight[k])
out = {"n_conversations": n, "weeks": a.weeks, "per_week": a.per_week, "total": total_slots,
       "mix": [{"category": k, "weight": weight[k], "pieces": alloc[k]} for k in order]}
Path(a.ranking).with_name("mix.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{total_slots} תכנים ב-{a.weeks} שבועות ({a.per_week} בשבוע), לפי {n} שיחות:")
for m in out["mix"]:
    print(f"  {m['category']}: {m['pieces']} תכנים (משקל {m['weight']})")
print(f"נכתב: {Path(a.ranking).with_name('mix.json')}")
