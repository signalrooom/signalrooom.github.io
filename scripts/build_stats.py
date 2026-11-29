"""Build data/stats.json (Data room charts) from data/deals.json.

data/deals.json holds one entry per weekly recap (weeks: start date = Monday, total in EUR M as
announced in the recap) and one entry per funding round (deals: week, name, amount in EUR M or null,
stage, sector, investors). Charts and KPIs cover the last WINDOW weeks.
Run: python3 scripts/build_stats.py
"""
import json, collections, datetime, pathlib
WINDOW = 10
STAGES = ["Pre-seed", "Seed", "Series A", "Series B", "Series C+", "Other"]
SECTORS = ["AI & software", "Data & fintech", "Cybersecurity", "Health & bio", "Hardware & robotics", "Climate & energy", "Consumer"]
root = pathlib.Path(__file__).resolve().parent.parent
src = json.loads((root / "data/deals.json").read_text())
weeks = sorted(src["weeks"], key=lambda w: w["start"])[-WINDOW:]
keep = {w["start"] for w in weeks}
D = [d for d in src["deals"] if d["week"] in keep]
for d in D:
    assert d["stage"] in STAGES, d
    assert d["sector"] in SECTORS, d
fmt = lambda iso: datetime.date.fromisoformat(iso).strftime("%b %-d")
end = datetime.date.fromisoformat(weeks[-1]["start"]) + datetime.timedelta(days=6)
period = f"{fmt(weeks[0]['start'])} to {end.strftime('%b %-d')}, {end.year}"
st = collections.Counter(d["stage"] for d in D)
sec = collections.defaultdict(lambda: [0, 0.0])
for d in D:
    sec[d["sector"]][0] += 1; sec[d["sector"]][1] += d["amount"] or 0
inv = collections.Counter(i for d in D for i in d["investors"])
amts = sorted(d["amount"] for d in D if d["amount"])
n = len(amts)
med = round(amts[n // 2] if n % 2 else (amts[n // 2 - 1] + amts[n // 2]) / 2, 1)
top = sorted([d for d in D if d["amount"]], key=lambda d: -d["amount"])[:8]
out = {
    "source": f"{src['source']}, {len(weeks)} weeks ({period})",
    "period": period,
    "kpis": {"total": round(sum(w["total"] for w in weeks), 1), "deals": len(D), "median": med,
             "ai_share": round(100 * sec["AI & software"][0] / len(D)), "weeks": len(weeks)},
    "weeks": [{"week": "Week of " + fmt(w["start"]), "total": w["total"], "deals": sum(1 for d in D if d["week"] == w["start"])} for w in weeks],
    "stages": [{"label": s, "value": st[s]} for s in STAGES],
    "sectors": sorted([{"label": k, "deals": v[0], "amount": round(v[1], 1)} for k, v in sec.items()], key=lambda x: -x["deals"]),
    "investors": [{"label": k, "value": v} for k, v in inv.most_common(10)],
    "top": [{"label": d["name"], "value": d["amount"], "stage": d["stage"]} for d in top],
}
(root / "data/stats.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(out["period"], out["kpis"])
