"""Rank title + thumbnail packages, then check the script or finished video keeps the promise.

python packaging.py rank PACKAGES.json      score, reject, rank, explain
python packaging.py promise PACKAGES.json ID   does the script back every claim, early enough?
python packaging.py select PACKAGES.json    best package that passes everything (exit 1 if none)

Category scores (0-10) are judgments made with the anchors in 11.01-content-brief.md. This file does
the arithmetic, measures the image, and enforces the rules that a good score must not override.
"""
import pathlib, re, sys
from common import config, load, similarity, words
from thumbnail import measure


def concept(scores, cfg):
    """The original four-criteria topic score, 1-5 each, unchanged."""
    r = cfg["concept_rules"]
    total = sum(scores[c] for c in r["criteria"])
    return total, "pursue" if total >= r["pursue_at"] else "hold"


def assess(p, fmt, cfg, base):
    r, scores, notes = cfg["package_rules"], dict(p["scores"]), []
    if set(scores) != set(cfg["package_weights"]) or not all(0 <= v <= 10 for v in scores.values()):
        raise ValueError(f"package {p['id']}: scores must be 0-10 for exactly {list(cfg['package_weights'])}")

    def cap(names, why):
        notes.append(why)
        for n in names:
            scores[n] = min(scores[n], r["failed_check_cap"])

    title, t = p["title"], p["thumbnail"]
    if len(title) > r["max_title_chars"]:
        cap(["mobile_readability"], f"title is {len(title)} characters and will be cut off")
    for g in r["generic_phrases"]:
        if re.search(rf"\b{re.escape(g)}\b", title.lower()):
            cap(["curiosity", "originality"], f"generic phrase: {g}")
    text = t.get("text", "")
    if text and len(words(text) & words(title)) / max(len(words(text)), 1) > r["max_text_title_overlap"]:
        cap(["synergy"], "thumbnail text repeats the title")
    measured = None
    if t.get("image"):
        measured = measure(base / t["image"], fmt, t["subject_box"], text, t.get("text_box"), cfg)
        for f in measured["fails"]:
            cap(["mobile_readability"] if "text" in f else ["visual_clarity", "mobile_readability"], f)
    else:
        notes.append("no image yet, so the visual scores are unchecked")

    reject = []
    if p.get("misleading"):
        reject.append("misleading: " + p["misleading"])
    if p["scores"]["accuracy"] < r["min_accuracy"]:
        reject.append("accuracy below the minimum")
    if not p.get("evidence"):
        reject.append("no evidence that the video delivers the promise")
    total = sum(cfg["package_weights"][k] * v / 10 for k, v in scores.items())
    return {**p, "total": round(total, 1), "capped_scores": scores, "notes": notes, "reject": reject, "measured": measured}


def rank(data, base, cfg=None):
    cfg = cfg or config()
    r, first = cfg["package_rules"], [p for p in data["packages"] if not p.get("improves")]
    ids = [p["id"] for p in data["packages"]]
    if len(set(ids)) != len(ids):
        raise ValueError("package ids must be unique")
    problems = []
    if len(first) < r["min_concepts"]:
        problems.append(f"only {len(first)} distinct packages, need {r['min_concepts']}")
    comps = [p["thumbnail"]["composition"].lower().strip() for p in first]
    problems += [f"composition used twice: {c}" for c in sorted({c for c in comps if comps.count(c) > 1})]
    for i, a in enumerate(first):
        for b in first[i + 1:]:
            if similarity(a["title"], b["title"]) > r["max_title_similarity"]:
                problems.append(f"titles {a['id']} and {b['id']} are variations of each other")
    if first and len(first) == len(ids):
        problems.append("the leading packages have not been improved yet")
    ranked = [assess(p, data["format"], cfg, base) for p in data["packages"]]
    return sorted(ranked, key=lambda p: (bool(p["reject"]), -p["total"])), problems


def _plain(s):
    return re.findall(r"[^\W_]+", s.lower().replace("’", "").replace("'", ""))


def script_words(path):
    """[(word, seconds or None)] from the animation's timing.json or a plain text script."""
    if path.suffix == ".json":
        return [(w, x[2]) for line in load(path) for x in line["words"] for w in _plain(x[0])]
    return [(w, None) for w in _plain(path.read_text(encoding="utf-8"))]


def check_promise(p, fmt, script, cfg):
    limit, spoken, out, setup = cfg["promise"][fmt]["setup_by_seconds"], [w for w, _ in script], [], False
    kinds = {e["kind"] for e in p["evidence"]}
    for e in p["evidence"]:
        q = _plain(e["quote"])
        at = next((i for i in range(len(spoken) - len(q) + 1) if q and spoken[i:i + len(q)] == q), None)
        if at is None:
            out.append(f"not in the script: \"{e['quote']}\"")
        elif e["kind"] == "setup":
            t = script[at][1]
            t = at / 3.6 if t is None else t  # 3.6 words a second is the measured pace of episode one
            setup = setup or t <= limit
            if t > limit:
                out.append(f"\"{e['quote']}\" arrives at {t:.0f} s, after the {limit} s limit for confirming the click")
    if setup:
        out = [x for x in out if "after the" not in x]
    out += [f"no {k} evidence listed" for k in ("setup", "payoff") if k not in kinds]
    return out


def select(data, base, cfg=None):
    cfg = cfg or config()
    ranked, problems = rank(data, base, cfg)
    script, why = script_words(base / data["script"]) if data.get("script") else None, []
    for p in ranked:
        bad = list(p["reject"])
        if p["total"] < cfg["package_rules"]["min_score"]:
            bad.append(f"scores {p['total']}, below {cfg['package_rules']['min_score']}")
        if not p["thumbnail"].get("image"):
            bad.append("no image to check")
        if script:
            bad += check_promise(p, data["format"], script, cfg)
        if not bad and not problems:
            return p, problems, why
        why.append((p["id"], bad))
    return None, problems, why


def main(argv):
    if len(argv) < 2 or argv[0] not in ("rank", "promise", "select"):
        sys.exit(__doc__)
    path, cfg = pathlib.Path(argv[1]), config()
    data = load(path)
    if argv[0] == "promise":
        p = next((p for p in data["packages"] if p["id"] == argv[2]), None) if len(argv) > 2 else None
        if not p or not data.get("script"):
            sys.exit("need a known package id, and a script in the packages file")
        bad = check_promise(p, data["format"], script_words(path.parent / data["script"]), cfg)
        print("\n".join(bad) or "promise kept: every claim is in the script and the opening confirms the click")
        return bool(bad)
    if argv[0] == "rank":
        ranked, problems = rank(data, path.parent, cfg)
        if data.get("concept"):
            print("concept: %d/20, %s" % concept(data["concept"], cfg))
        for p in ranked:
            print(f"\n{'REJECTED' if p['reject'] else p['total']}  [{p['id']}] {p['title']}\n  thumbnail: {p['thumbnail']['idea']}")
            for label, items in (("+", p.get("strengths", [])), ("-", p.get("weaknesses", [])), ("check", p["notes"]), ("reject", p["reject"])):
                for i in items:
                    print(f"  {label} {i}")
            if p["measured"]:
                print("  measured", p["measured"]["measures"])
        print("\nset problems:", "; ".join(problems) or "none")
        return bool(problems)
    chosen, problems, why = select(data, path.parent, cfg)
    for i, bad in why:
        print(f"passed over {i}: {'; '.join(bad) or 'set problems'}")
    print("set problems:", "; ".join(problems) or "none")
    print(f"selected {chosen['id']} ({chosen['total']}): {chosen['title']}" if chosen else "nothing is ready: fix the reasons above")
    return not chosen


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
