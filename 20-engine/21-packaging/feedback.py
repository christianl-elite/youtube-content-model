"""Record real results, say what went wrong, and move the scoring weights slowly.

python feedback.py import STUDIO_EXPORT.csv short|long   add a YouTube Studio export
python feedback.py report                      diagnose every video
python feedback.py learn [--apply]             propose new weights, or save them

Results live in 40-data/42-performance/42.01-results.csv. Leave a cell empty when you don't have the
number: nothing is estimated. Fill retention, traffic and test results by hand from Studio.
"""
import csv, datetime, json, re, statistics, sys
from common import HERE, ROOT, config, load

RESULTS = ROOT / "40-data/42-performance/42.01-results.csv"
HISTORY = ROOT / "40-data/42-performance/42.02-weight-history.json"
FIELDS = ["video_id", "title", "format", "published", "as_of", "package_file", "package_id", "impressions", "ctr", "viewed_rate", "views",
          "avg_view_seconds", "avg_percent_viewed", "retention_30s", "traffic_sources", "revenue", "rpm", "thumbnail_test"]
NUMBERS = {"impressions", "ctr", "viewed_rate", "views", "avg_view_seconds", "avg_percent_viewed", "retention_30s", "revenue", "rpm"}
STUDIO = {"content": "video_id", "video title": "title", "video publish time": "published", "impressions": "impressions",
          "impressions click-through rate (%)": "ctr", "views": "views", "average view duration": "avg_view_seconds",
          "average percentage viewed (%)": "avg_percent_viewed", "stayed to watch (%)": "viewed_rate", "rpm (usd)": "rpm", "estimated revenue (usd)": "revenue"}


def _num(x):
    x = (x or "").strip().replace(",", "").rstrip("%")
    if ":" in x:
        s = 0
        for part in x.split(":"):
            s = s * 60 + float(part)
        return s
    return float(x) if x else None


def _date(x):
    for f in ("%Y-%m-%d", "%b %d, %Y"):
        try:
            return datetime.datetime.strptime(x.strip(), f).date()
        except ValueError:
            pass
    raise ValueError(f"unreadable date: {x!r}")


def read(path=RESULTS):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in NUMBERS:
            r[k] = _num(r.get(k))
        r["views_per_day"] = None
        if r["views"] is not None and r.get("published") and r.get("as_of"):
            r["views_per_day"] = round(r["views"] / max((_date(r["as_of"]) - _date(r["published"])).days, 1), 1)
    return rows


def import_studio(path, fmt, results=RESULTS):
    """Update matching videos and append new ones. Cells filled in by hand are kept."""
    if fmt not in ("short", "long"):
        raise ValueError("format must be short or long")
    with open(path, encoding="utf-8-sig", newline="") as f:
        new = [{STUDIO[k.strip().lower()]: v for k, v in r.items() if k and k.strip().lower() in STUDIO} for r in csv.DictReader(f)]
    new = [r for r in new if r.get("video_id") and r["video_id"].lower() != "total"]
    if not new:
        raise ValueError("no videos found: export the table from Studio's Advanced mode with one row per video")
    with open(results, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    known = {r["video_id"]: r for r in rows}
    for n in new:
        r = known.get(n["video_id"])
        if r is None:
            r = known[n["video_id"]] = {"video_id": n["video_id"], "format": fmt}
            rows.append(r)
        r.update({k: v for k, v in n.items() if v}, as_of=datetime.date.today().isoformat())
    with open(results, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, restval="", extrasaction="ignore")
        w.writeheader(); w.writerows(rows)
    return len(new)


def diagnose(v, others, cfg):
    """One main cause, judged against this channel's own median once there is one."""
    c = cfg["feedback"]
    if (v["impressions"] or 0) < c["min_impressions"]:
        return "not enough data", f"fewer than {c['min_impressions']} impressions recorded"
    peers = [o for o in others if o["format"] == v["format"] and o is not v]

    def level(k, start):
        if v[k] is None:
            return None
        xs = [o[k] for o in peers if o[k] is not None]
        if len(xs) < c["min_baseline_videos"]:
            return None if start is None else -1 if v[k] < start[0] else 1 if v[k] >= start[1] else 0
        m = statistics.median(xs)
        return -1 if v[k] < m * c["low_vs_median"] else 1 if v[k] >= m * c["high_vs_median"] else 0

    s = c["starting"]
    click = level("ctr", (s["ctr"], s["good_ctr"])) if v["format"] == "long" else level("viewed_rate", (s["viewed_rate"], s["viewed_rate"] * 1.2))
    intro = level("retention_30s", (s["retention_30s"], s["retention_30s"] * 1.3))
    hold = level("avg_percent_viewed", (s["avg_percent_viewed"][v["format"]],) * 2)
    reach = level("impressions", None)
    if click is None and intro is None and hold is None:
        return "not enough data", "add click rate (or viewed rate for Shorts) and retention from Studio"
    if click == 1 and intro == -1:
        return "mismatched expectations", "people click, then leave at once: the opening does not match the title and thumbnail"
    if click == -1:
        return ("weak packaging", "viewers who click stay: change the title and thumbnail, keep the video") if intro != -1 and hold != -1 else \
               ("weak packaging and content", "few click and few stay: test the topic again with new packaging before making more")
    if intro == -1:
        return "ineffective introduction", "confirm the promise sooner"
    if hold == -1:
        return "retention problem", "the opening works but the middle loses people: cut or add a turn"
    if reach == -1:
        return "weak topic demand", "clicks and retention are fine but YouTube finds few people to show it to"
    return "no clear problem", "at or above normal on the numbers recorded"


def _corr(a, b):
    if len(set(a)) < 2 or len(set(b)) < 2:
        return 0.0
    return statistics.correlation(a, b)


def learn(rows, cfg, packages=lambda r: load(ROOT / r["package_file"])["packages"]):
    """Nudge each weight by its correlation with click performance, shrunk hard while data is thin."""
    c, old, best = cfg["feedback"], cfg["package_weights"], None
    for fmt, key in (("long", "ctr"), ("short", "viewed_rate")):  # never mixed: the two are not comparable
        use = [r for r in rows if r["format"] == fmt and r[key] is not None and r.get("package_file") and r.get("package_id")
               and (r["impressions"] or 0) >= c["min_impressions"]]
        if best is None or len(use) > len(best[1]):
            best = (key, use)
    key, use = best
    if len(use) < c["learn_min_videos"]:
        return None, f"{len(use)} usable videos, need {c['learn_min_videos']}: weights stay as they are"
    scores = [next(p["scores"] for p in packages(r) if p["id"] == r["package_id"]) for r in use]
    result, trust = [r[key] for r in use], len(use) / (len(use) + c["learn_shrink"])
    # accuracy is a promise to viewers, not a click lever, so results never move it
    moved = {k: w * (1 + c["learn_max_step"] * trust * _corr([s[k] for s in scores], result)) for k, w in old.items() if k != "accuracy"}
    scale = (100 - old["accuracy"]) / sum(moved.values())
    return {**{k: round(w * scale, 2) for k, w in moved.items()}, "accuracy": old["accuracy"]}, f"based on {len(use)} videos and {key}"


def main(a):
    if not a or a[0] not in ("import", "report", "learn"):
        sys.exit(__doc__)
    if a[0] == "import":
        if len(a) != 3:
            sys.exit(__doc__)
        print("updated", import_studio(a[1], a[2]), "videos in", RESULTS)
        return
    cfg, rows = config(), read()
    if a[0] == "report":
        causes = []
        for v in sorted(rows, key=lambda r: r["published"] or ""):
            cause, why = diagnose(v, rows, cfg)
            causes.append(cause)
            print(f"{v['title'] or v['video_id']}: {cause}. {why}. Views a day: {v['views_per_day'] if v['views_per_day'] is not None else 'unknown'}")
        for cause in {x for x in causes[-5:] if x not in ("no clear problem", "not enough data") and causes[-5:].count(x) >= 3}:
            print(f"\nRepeated in the last five: {cause}. Change that step of the brief, and only that step.")
        if not rows:
            print("no results recorded yet")
        return
    new, why = learn(rows, cfg)
    print(why)
    if not new:
        return
    for k, w in new.items():
        print(f"  {k}: {cfg['package_weights'][k]} -> {w}")
    if "--apply" in a:
        log = load(HISTORY) if HISTORY.exists() else []
        log.append({"date": datetime.date.today().isoformat(), "why": why, "before": cfg["package_weights"], "after": new})
        HISTORY.write_text(json.dumps(log, indent=1), encoding="utf-8")
        path = HERE / "config.json"
        # replace only the weights line so the rest of the file stays as written
        path.write_text(re.sub(r'"package_weights": \{[^}]*\}', '"package_weights": ' + json.dumps(new), path.read_text(encoding="utf-8")), encoding="utf-8")
        print("saved")


if __name__ == "__main__":
    main(sys.argv[1:])
