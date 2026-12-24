"""Find breakout videos relative to each channel's own normal, using public listings only.

python research.py scan OUT.json "search phrase" ["another phrase"] [--channels 12] [--shorts]
python research.py traits RESEARCH.json TAGS.json

A breakout is judged against the uploads nearest to it in the channel's own list, so old videos are
compared with old ones. That removes most of the age and channel-size effect without exact dates.
Views show what happened, not why. Impressions, click rate and retention are private and never guessed.
"""
import datetime, json, re, statistics, subprocess, sys, urllib.request
from common import config, load, similarity, words


def listing(url, n):
    r = subprocess.run(["yt-dlp", "--flat-playlist", "--extractor-args", "youtubetab:approximate_date", "-J",
                        "--playlist-end", str(n), "--", url], capture_output=True, text=True, timeout=180)
    if r.returncode or not r.stdout.strip():
        print("skipped", url, r.stderr.strip()[-160:], file=sys.stderr)
        return {"entries": []}
    return json.loads(r.stdout)


def shorts_listing(channel):
    """yt-dlp leaves Shorts views empty, so read them from the labels on the channel's own Shorts page."""
    url = f"https://www.youtube.com/channel/{channel}/shorts"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US"})
    try:
        html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
    except OSError as e:
        print("skipped", url, e, file=sys.stderr)
        return {"entries": []}
    return {"entries": parse_shorts(html)}


def parse_shorts(html):
    out, scale = [], {"thousand": 1e3, "million": 1e6, "billion": 1e9}
    for vid, label in re.findall(r'"entityId":"shorts-shelf-item-([\w-]{11})","accessibilityText":("(?:[^"\\]|\\.)*")', html):
        m = re.match(r"(.*), ([\d.,]+)(?: (thousand|million|billion))? views? - play Short$", json.loads(label), re.S)
        if m:
            out.append({"id": vid, "title": m[1], "view_count": round(float(m[2].replace(",", "")) * scale.get(m[3], 1))})
    return out


def score_channel(videos, cfg):
    """Adds ratio = views / median views of the nearest uploads by position."""
    c, vs = cfg["research"], [v for v in videos if v.get("view_count") is not None]
    for i, v in enumerate(vs):
        near = sorted((j for j in range(len(vs)) if j != i), key=lambda j: abs(j - i))[:c["neighbors"]]
        mid = statistics.median(vs[j]["view_count"] for j in near) if len(near) >= c["min_neighbors"] else 0
        v["ratio"] = round(v["view_count"] / mid, 2) if mid else None
    return vs


def pairs(videos, cfg, phrases=()):
    """Each on-topic breakout beside a similar title that underperformed, from the same channel if possible."""
    c, topic = cfg["research"], words(" ".join(phrases))
    weak = [v for v in videos if v["ratio"] is not None and v["ratio"] <= c["underperform_at"]]
    out = []
    for b in sorted((v for v in videos if (v["ratio"] or 0) >= c["breakout_at"] and (not topic or topic & words(v["title"]))), key=lambda v: -v["ratio"]):
        close = [w for w in weak if similarity(b["title"], w["title"]) >= c["similar_title"]]
        best = max(close, key=lambda w: (w["channel"] == b["channel"], similarity(b["title"], w["title"])), default=None)
        if best:
            out.append({"breakout": b, "underperformer": best})
    return out


def crowding(videos, now, cfg):
    """How recent uploads for one phrase are doing."""
    recent = [v for v in videos if v.get("timestamp") and now - v["timestamp"] <= 366 * 86400 and v.get("view_count") is not None]
    if len(recent) < 10:
        return {"recent": len(recent), "verdict": "too few recent uploads to judge"}
    views = [v["view_count"] for v in recent]
    under = sum(x < 1000 for x in views) / len(views)
    return {"recent": len(recent), "median_views": statistics.median(views), "share_under_1000": round(under, 2),
            "verdict": "crowded: most new uploads go unseen" if under >= cfg["research"]["crowded_share_under_1000"] else "not crowded on this sample"}


def scan(phrases, n_channels=12, shorts=False, cfg=None):
    # shortcut: search ranks popular videos first, so crowding looks milder than it is; sample channel listings too if that matters
    cfg, now, found, out = cfg or config(), datetime.datetime.now().timestamp(), {}, {"phrases": {}}
    for q in phrases:
        es = [e for e in listing(f"ytsearch60:{q}", 60).get("entries", []) if e and e.get("channel_id")]
        out["phrases"][q] = crowding(es, now, cfg)
        for e in es:
            found.setdefault(e["channel_id"], []).append(e)
    # channels that show up most for these phrases, not the biggest ones
    top = sorted(found, key=lambda c: -len(found[c]))[:n_channels]
    videos = []
    for c in top:
        d = shorts_listing(c) if shorts else listing(f"https://www.youtube.com/channel/{c}/videos", 40)
        rows = [{"id": e["id"], "title": e["title"], "view_count": e.get("view_count"), "timestamp": e.get("timestamp"),
                 "duration": e.get("duration"), "channel": d.get("channel") or found[c][0].get("channel"),
                 "subscribers": d.get("channel_follower_count")} for e in d["entries"] if e and e.get("title")]
        videos += score_channel(rows, cfg)
    for v in videos:
        if v["timestamp"]:
            v["views_per_day"] = round(v["view_count"] / max((now - v["timestamp"]) / 86400, 1), 1)
    return {**out, "scanned": datetime.date.today().isoformat(), "format": "short" if shorts else "long",
            "channels": len({v["channel"] for v in videos}), "videos": videos, "pairs": pairs(videos, cfg, phrases)}


def traits(videos, tags, cfg=None):
    """tags: {video id: [trait, ...]} for both groups. Difference in how often each trait appears."""
    c = (cfg or config())["research"]
    hi = [tags[v["id"]] for v in videos if v["id"] in tags and (v["ratio"] or 0) >= c["breakout_at"]]
    lo = [tags[v["id"]] for v in videos if v["id"] in tags and v["ratio"] is not None and v["ratio"] <= c["underperform_at"]]
    if not hi or not lo:
        raise ValueError("tag at least one breakout and one underperformer, or there is nothing to compare")
    rows = [{"trait": t, "breakouts": round(sum(t in x for x in hi) / len(hi), 2), "underperformers": round(sum(t in x for x in lo) / len(lo), 2)}
            for t in sorted({t for x in hi + lo for t in x})]
    for r in rows:
        r["gap"] = round(r["breakouts"] - r["underperformers"], 2)
    enough = min(len(hi), len(lo)) >= c["min_group_for_traits"]
    return {"breakouts": len(hi), "underperformers": len(lo), "traits": sorted(rows, key=lambda r: -r["gap"]),
            "read_as": "a pattern worth testing, not a cause" if enough else "too few videos: treat as ideas only"}


def main(a):
    if len(a) == 3 and a[0] == "traits":
        print(json.dumps(traits(load(a[1])["videos"], load(a[2])), indent=1))
        return
    if len(a) < 3 or a[0] != "scan":
        sys.exit(__doc__)
    rest, n = a[2:], 12
    if "--channels" in rest:
        i = rest.index("--channels"); n = int(rest[i + 1]); del rest[i:i + 2]
    r = scan([x for x in rest if x != "--shorts"], n, "--shorts" in rest)
    with open(a[1], "w", encoding="utf-8") as f:
        json.dump(r, f, indent=1, ensure_ascii=False)
    for q, c in r["phrases"].items():
        print(q, c)
    print(len(r["videos"]), "videos from", r["channels"], "channels")
    for p in r["pairs"][:15]:
        b, w = p["breakout"], p["underperformer"]
        print(f"\n{b['ratio']}x {b['view_count']:,} | {b['title']} | {b['channel']}\n  vs {w['ratio']}x {w['view_count']:,} | {w['title']} | {w['channel']}")


if __name__ == "__main__":
    main(sys.argv[1:])
