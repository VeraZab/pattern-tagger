"""The results page: where a run fails, why, and on which designs.

    python -m second_try.results_page

One row per graded run, v3 first. A row opens to its grid, and the grid opens to causes and
designs. With two or more runs, A and B compare any two. Writes data/benchmark/second_try.html (http://localhost:8765/second_try.html).
Each row says whether its change helped and what to fix next. After a run is graded, sort its failures in
failure_causes.json first (anything left out shows up as "Not sorted yet"), and say under `aims` what its
change was meant to fix: an opened row starts with how that moved.
"""

import base64
import difflib
import io
import json
import re
from collections import Counter, defaultdict
from html import escape as e
from pathlib import Path

from PIL import Image

from shared.step5_analysis.score import grades

OUT = Path("data/benchmark/second_try.html")
CAUSES = json.loads(Path("second_try/failure_causes.json").read_text())
TYPES = ["florals", "geometric", "holiday", "kids", "textures"]
CHECKS = {
    "D1": ("True, useful tags", "Every tag is true of the design and a word buyers search"),
    "D2": ("Right audience and style", "The buyer and Spoonflower style suit the design"),
    "D3": ("Specific and general", "A mix of specific and general tags, nothing said twice"),
    "D4": ("Consistent", "All the choices tell one story"),
    "D5": ("Title", "The most specific true words, naming the subject or theme"),
    "D6": ("Description", "Natural, true, and not a repeat of the tags"),
    "D7": ("IP safe", "No brands, characters or living artists"),
}


def load(run: Path) -> dict:
    """Grades, listings and causes of one run, by design (florals/2)."""
    g = {k.split("/", 1)[1]: v for k, v in grades(run).items()}
    items = {r["trace_id"].split("/", 1)[1]: r for r in map(json.loads, (run / "items.jsonl").open()) if r["status"] == "ok"}
    sorted_ = CAUSES["runs"].get(run.name, {})
    word = {w: c for c, ws in sorted_.get("D1", {}).items() for w in ws}
    why = {}  # design -> check -> {cause: [bad tags]}
    for d, v in g.items():
        why[d] = {}
        for c in CHECKS:
            if v[c]["pass"]:
                continue
            found = defaultdict(list)
            if c == "D1":
                for t in v[c]["bad_tags"]:
                    found[word.get(t, "D1?")].append(t)
                if not found:  # failed without naming a tag, for its summary
                    found[sorted_.get("D1 without a tag", {}).get(d, "D1?")] = []
            else:
                for x in sorted_.get(c, {}).get(d, [f"{c}?"]):
                    found[x] = []
            why[d][c] = dict(found)
    note = json.loads((run / "run.json").read_text()).get("note", "")
    return {"name": run.name, "note": note, "g": g, "items": items, "why": why, "prompt": prompt_text(run)}


AGAIN: set[str] = set()  # runs of a prompt that already ran once at the same temperature: run again
TEMP: dict[str, float] = {}  # each run's tagger temperature; 0.7 until 2026-12-20, then 0.2


def label(name: str) -> str:
    p = name.split("_fal-")[0]
    if p == "tagger_a_v3":
        return "v3, the baseline"
    t = TEMP.get(name, 0.7)
    return p.replace("tagger_2_", "") + ("" if t == 0.7 else f" at {t:g}") + (" again" if name in AGAIN else "")


def cells(r: dict) -> dict:
    return {(c, t): sum(not v[c]["pass"] for d, v in r["g"].items() if d.startswith(t + "/")) for c in CHECKS for t in TYPES}


def was(now, before) -> str:
    return "" if before is None or before == now else f'<span class="was">was {before}</span>'


def grid(r: dict, prev: dict | None) -> str:
    """Where one run fails. The rest opens from it on a click, drawn by the script from DATA."""
    g, n = r["g"], len(r["g"])
    size = {t: sum(d.startswith(t + "/") for d in g) for t in TYPES}
    cell, before = cells(r), prev and cells(prev)
    fail = {c: sum(cell[c, t] for t in TYPES) for c in CHECKS}
    h = ['<h3>Where it fails</h3><p class="sub">Designs that fail each check, worst check first. Click a square, a check or a design type to see why.'
         + (" Small numbers are the run before." if prev else "") + "</p>"
         '<div class="scroll"><table class="heat"><thead><tr><th>Check</th>'
         + "".join(f'<th class="t"><button class="open" data-type="{t}">{t.capitalize()}</button><small>{size[t]} designs</small></th>' for t in TYPES)
         + '<th class="t">All fails</th><th class="t">Pass rate</th></tr></thead><tbody>']
    for c in sorted(CHECKS, key=lambda c: -fail[c]):
        name = f'<button class="open" data-check="{c}">{CHECKS[c][0]}</button>' if fail[c] else CHECKS[c][0]
        h.append(f'<tr><th scope="row">{name} <span class="id">{c}</span><small>{CHECKS[c][1]}</small></th>')
        for t in TYPES:
            k = cell[c, t]
            step = max(round(6 * k / size[t]), 1) if k else 0
            tip = f"{t.capitalize()}, {c}: {k} of {size[t]} fail"
            inner = f'{k}{was(k, before and before[c, t])}'
            h.append(f'<td><button class="sq s{step} open" data-check="{c}" data-type="{t}" title="{tip}" aria-label="{tip}">{inner}</button></td>' if k else f'<td><span class="sq s0" title="{tip}">{inner}</span></td>')
        h.append(f'<td class="num"><b>{fail[c]}</b>{was(fail[c], before and sum(before[c, t] for t in TYPES))}</td><td class="num">{(n - fail[c]) / n:.0%}</td></tr>')
    h.append('</tbody></table></div><p class="key" aria-hidden="true">None fail ' + "".join(f'<i class="s{i}"></i>' for i in range(7)) + " All fail</p>")
    return "".join(h) + '<div class="panel" tabindex="-1" hidden></div>'


def row(r: dict, prev: dict | None, opened: bool, several: bool) -> str:
    """One run in the list: its scores, and its grid when opened."""
    g, n, i = r["g"], len(r["g"]), e(r["name"])
    score = lambda x: sum(v["overall"] for v in x["g"].values())
    bad = lambda x: sum(len(v["D1"].get("bad_tags", [])) for v in x["g"].values())
    pair = (f'<span class="pair"><button class="pk" data-side="a" data-run="{i}" aria-pressed="false" aria-label="{e(label(r["name"]))} as A">A</button>'
            f'<button class="pk" data-side="b" data-run="{i}" aria-pressed="false" aria-label="{e(label(r["name"]))} as B">B</button></span>') if several else ""
    aim = CAUSES.get("aims", {}).get(r["name"], {})
    title = label(r["name"]) + (f': {aim["tried"]}' if aim else "")
    change = (f'Prompting technique: {aim["method"]}' if aim else r["note"]) if prev else "Where we start. Nothing changed yet."
    if aim.get("base") and prev:
        change += f". Started from {label(prev['name'])}, compared with it"
    if aim.get("taken_out"):
        change += f". Taken out: {aim['taken_out']}"
    return (f'<section class="run" data-run="{i}"><div class="head">{pair}<button class="tog" aria-expanded="{str(opened).lower()}">'
            f'<span class="nm"><b>{e(title)}</b><small>{e(change)}</small>{verdict(r, prev)}</span>'
            f'<span class="sc"><b>{score(r)} of {n}</b><small>pass all 7</small>{was(score(r), prev and score(prev))}</span>'
            f'<span class="sc"><b>{bad(r)}</b><small>bad tags</small>{was(bad(r), prev and bad(prev))}</span></button></div>'
            f'<div class="body"{"" if opened else " hidden"}>{moved(r, prev)}{worst(r, prev)}{grid(r, prev)}</div></section>')


def problems(r: dict) -> dict:
    """Every reason a design fails, split by check, reason and (for a bad tag) its tag category.
    For each: the designs, the bad words, and the designs where it is the only thing failing that check."""
    out = defaultdict(lambda: {"d": set(), "w": Counter(), "only": set()})
    for d, w in r["why"].items():
        tags = r["items"][d]["listing"]["tags"]
        for c, f in w.items():
            keys = set()
            for x, ts in f.items():
                for t in ts or [None]:
                    k = (c, x, next((k for k, v in tags.items() if t in v), None) if t else None)
                    keys.add(k)
                    out[k]["d"].add(d)
                    if t:
                        out[k]["w"][t] += 1
            if len(keys) == 1:
                out[keys.pop()]["only"].add(d)
    return dict(out)


def rank(p: dict) -> list:
    """Most designs first, then most bad tags, then most designs it alone keeps from passing."""
    return sorted(p, key=lambda k: (-len(p[k]["d"]), -p[k]["w"].total(), -len(p[k]["only"]), k))


def name(k: tuple) -> str:
    c, x, cat = k
    return CAUSES["causes"].get(x, ["", "Not sorted yet"])[1] + (f" in {cat.replace('_', ' ')}" if cat else "")


def worst(now: dict, before: dict | None) -> str:
    """Every problem of one run, worst first: designs it fails, the run before, and what fixing it alone gains."""
    p, q, n = problems(now), before and problems(before), len(now["g"])
    if not p:
        return ""
    passing = {c: sum(v[c]["pass"] for v in now["g"].values()) for c in CHECKS}

    def one(i, k):
        c, x, cat = k
        v, d = p[k], sorted(p[k]["d"], key=lambda d: (TYPES.index(d.split("/")[0]), int(d.split("/")[1])))
        b = q.get(k) if q is not None else None
        was_ = "" if q is None else '<span class="was">new</span>' if b is None else f'<span class="was">was {len(b["d"])}</span>'
        words = ", ".join(t for t, _ in v["w"].most_common(4))
        gain = len(v["only"])
        fix = f'{c} {passing[c]} \u2192 <b>{passing[c] + gain}</b>' if gain else '<span class="sub">other problems remain</span>'
        tags = f' <small>{v["w"].total()} bad tags</small>' if v["w"] else ""
        rows = "".join(f'<div class="chg"><img data-d="{e(x_)}" alt=""><span><b>{e(now["items"][x_]["listing"]["title"])}</b>'
                       + (f'<br>{", ".join(f"<mark>{e(t)}</mark>" for t in sorted(set(now["why"][x_][c].get(x, []))) if t in v["w"] and next((k_ for k_, ts in now["items"][x_]["listing"]["tags"].items() if t in ts), None) == cat)}' if v["w"] else "")
                       + ("" if x_ in v["only"] else f'<br><small>Also fails {CHECKS[c][0].lower()} for another reason</small>') + "</span></div>" for x_ in d)
        return (f'<details class="wp"><summary><span class="rk">{i}</span><span><b>{e(name(k))}</b><small>{CHECKS[c][0]} ({c})'
                f'{" \u00b7 " + e(words) if words else ""}</small></span>'
                f'<span class="bar"><i style="width:{len(d) / n * 100:.0f}%"></i><span>{len(d)}{tags}{was_}</span></span>'
                f'<span class="fx">{fix}</span></summary><div class="more">{rows}</div></details>')

    order = rank(p)
    head = '<div class="wh"><span></span><span>Problem</span><span>Designs</span><span>If fixed alone</span></div>'
    top = "".join(one(i + 1, k) for i, k in enumerate(order[:8]))
    rest = "".join(one(i + 9, k) for i, k in enumerate(order[8:]))
    gone = [k for k in (rank(q) if q else []) if k not in p]
    return (f'<h3>Worst problems in {e(label(now["name"]))}</h3><p class="sub">Every reason a design fails, split by check and tag category, '
            'most designs first. Click one to see the designs.</p><div class="worst">' + head + top
            + (f'<details class="all"><summary class="lk">Show all {len(order)}</summary>{rest}</details>' if rest else "") + "</div>"
            + (f'<p class="sub">Gone since the run before: {e("; ".join(name(k).lower() + f" ({CHECKS[k[0]][0].lower()}, was {len(q[k][chr(100)])})" for k in gone))}</p>' if gone else ""))


def found(r: dict, cats: list[str] | None = None) -> Counter:
    """(reason, word) for each bad tag, in every category or only in some."""
    return Counter((x, t) for d, w in r["why"].items() for x, tags in w.get("D1", {}).items() for t in tags
                   if not cats or any(t in r["items"][d]["listing"]["tags"][c] for c in cats))


def aimed(r: dict, aim: dict) -> Counter:
    """What the change was meant to fix: bad tags in its categories for a D1 cause, otherwise the designs
    (titles for a title cause, t_...) that fail for it."""
    tags = Counter(x for x, _ in found(r, aim["categories"]).elements())
    check = lambda x: CAUSES["causes"].get(x, ["D1"])[0]
    return Counter({x: tags[x] if check(x) == "D1" else sum(x in w.get(check(x), {}) for w in r["why"].values()) for x in aim["causes"]})


def unit(x: str) -> str:
    c = CAUSES["causes"].get(x, ["D1"])[0]
    return "bad tags" if c == "D1" else "bad titles" if c == "D5" else "designs"


def verdict(now: dict, before: dict | None) -> str:
    """For the row: did the fix work, what came of it overall, and the biggest reason in the check that fails most."""
    said, aim = "", CAUSES.get("aims", {}).get(now["name"])
    if aim and before and not aim["causes"]:
        # the same prompt run again: nothing aimed at, so only how much a run changes by chance
        passing = lambda r, c: sum(v[c]["pass"] for v in r["g"].values())
        said = (f'<small class="gl"><b>{e(aim.get("verdict", "By chance alone"))}: ' + ", ".join(f"{c} {passing(before, c)} \u2192 {passing(now, c)}" for c in aim["watch"])
                + f"</b></small><small>Overall: {found(before).total()} \u2192 {found(now).total()} bad tags</small>")
    elif aim and before:
        was_, is_ = aimed(before, aim), aimed(now, aim)
        units = {u: [sum(n for x, n in w.items() if unit(x) == u) for w in (was_, is_)] for u in dict.fromkeys(map(unit, aim["causes"]))}
        a, b = sum(was_.values()), sum(is_.values())
        # worked: at least halved, and no part of it left as it was
        word, kind = ("The fix didn\u2019t work", "down") if b >= a else ("The fix worked", "up") if b <= a / 2 and all(is_[x] < was_[x] for x in aim["causes"]) else ("The fix partly worked", "up")
        c, d = (sum(n for (x, _), n in found(r, aim["categories"]).items() if x not in aim["causes"]) for r in (before, now))
        said = f'<small class="gl"><b class="{kind}">{word}: ' + ", ".join(f"{x} \u2192 {y} {u}" for u, (x, y) in units.items()) + "</b>"
        t0, t1 = (found(r, aim["categories"]).total() for r in (before, now))
        # other reasons grew in the same categories: red when the category as a whole barely moved (fell less than a quarter)
        said += (f', <b class="down">but all bad {where(aim["categories"])} tags {t0} \u2192 {t1}</b>' if t1 > t0 * 0.75 else
                 f'; all bad {where(aim["categories"])} tags {t0} \u2192 {t1}') if d > c else ""
        said += f"</small><small>Overall: {found(before).total()} \u2192 {found(now).total()} bad tags</small>"
    p = problems(now)
    if not p:
        return said
    k = rank(p)[0]
    return f'{said}<small>Worst now: {e(name(k).lower())} ({len(p[k]["d"])} designs, {k[0]})</small>'


def where(cats: list[str]) -> str:
    return "every category" if len(cats) >= 8 else " and ".join(cats)


def moved(now: dict, before: dict | None) -> str:
    """What the change was meant to fix and how that moved, what got worse (both counted only in the
    categories it was about), then overall. Set by hand under `aims` in failure_causes.json: causes, categories, checks to watch; tried and method (what it
    fixes and what was wrong, and the prompting technique) title its row."""
    aim = CAUSES.get("aims", {}).get(now["name"])
    if not aim or not before:
        return ""

    def line(what, x, y, unit, fewer=True):
        kind = "" if x == y or (unit != "bad tags" and abs(x - y) <= 4) else "up" if (y < x) == fewer else "down"
        return f'<tr><th scope="row">{what}</th><td><b class="{kind}">{x} \u2192 {y}</b> {unit}</td></tr>'

    wa, wb, cats = found(before, aim["categories"]), found(now, aim["categories"]), where(aim["categories"])
    a, b = (Counter(x for x, _ in w.elements()) for w in (wa, wb))
    words = lambda x: ", ".join([t for (y, t), _ in (wb if b[x] > a[x] else wa).most_common() if y == x][:3])
    reason = lambda x: line(f'{e(CAUSES["causes"].get(x, ["", "Not sorted yet"])[1])} <small>{e(words(x))}</small>', a[x], b[x], "bad tags")
    table = lambda title, rows: f'<h3>{title}</h3><table class="aim">{"".join(rows)}</table>' if rows else ""
    grew = sorted((x for x in b if x not in aim["causes"] and b[x] > a[x]), key=lambda x: a[x] - b[x])
    was_, is_ = aimed(before, aim), aimed(now, aim)
    # in a check the aim works on (D3, D5...), other reasons that grew: a fix there can push the judge to another reason
    checks = {CAUSES["causes"][x][0] for x in aim["causes"] if CAUSES["causes"].get(x, ["D1"])[0] != "D1"}
    other = {**aim, "causes": [x for x, v in CAUSES["causes"].items() if v[0] in checks and x not in aim["causes"]]}
    oa, ob = aimed(before, other), aimed(now, other)
    grew_checks = [line(f'{e(CAUSES["causes"][x][1])} <small>{e(CHECKS[CAUSES["causes"][x][0]][0])}</small>', oa[x], ob[x], unit(x))
                   for x in sorted(other["causes"], key=lambda x: oa[x] - ob[x]) if ob[x] > oa[x]]
    goal = [reason(x) if unit(x) == "bad tags" else line(f'{e(CAUSES["causes"][x][1])}' + (" <small>in the title</small>" if unit(x) == "bad titles" else ""), was_[x], is_[x], unit(x)) for x in aim["causes"]]
    has = lambda r, w: sum(w in " | ".join([L["title"].lower(), *(t for c in aim["categories"] for t in L["tags"][c])]) for L in (x["listing"] for x in r["items"].values()))
    goal += [line(f"Uses \u201c{e(w)}\u201d", has(before, w), has(now, w), "designs") for w in aim.get("words", [])]
    passing = lambda r, c: sum(v["overall"] if c is None else v[c]["pass"] for v in r["g"].values())
    n = len(now["g"])
    total = [line("All bad tags", found(before).total(), found(now).total(), "bad tags")]
    total += [line(CHECKS[c][0], passing(before, c), passing(now, c), f"of {n} pass", False) for c in aim["watch"]]
    total.append(line("All 7 checks", passing(before, None), passing(now, None), f"of {n} pass", False))
    return (table(f"What we aimed at in {cats}", goal)
            + (table(f"What got worse in {cats}", [reason(x) for x in grew] + grew_checks) or f'<h3>What got worse in {cats}</h3><p class="sub">'
               + ("Nothing else: what we aimed at itself got worse, above." if any(is_[x] > was_[x] for x in aim["causes"]) else "Nothing.") + "</p>")
            + table("Overall, every category", total))


def made(image: str) -> dict:
    """The style and the prompt the design was made with, saved next to its image. The tagger never sees them."""
    m = json.loads(Path(image).with_suffix(".json").read_text())
    return {k: m.get(k) or "" for k in ("style", "audience", "motifs", "palette", "scale", "occasion", "prompt")}


def gallery(designs: dict[str, dict]) -> str:
    """The designs every run is tested on, by type and style."""
    styles = list(dict.fromkeys(m["style"] for m in designs.values()))
    at = defaultdict(list)
    for d, m in designs.items():
        at[d.split("/")[0], m["style"]].append(d)
    pics = lambda t, s: "".join(f'<button class="pic" data-design="{d}" aria-label="{t} {d.split("/")[1]}, {s}"><img data-img="{d}" alt=""></button>' for d in at[t, s])
    return (f'<section class="designs"><div class="head"><button class="tog" aria-expanded="false"><span class="nm"><b>Synthetic data, first set</b><small>The first {len(designs)} of our 60 AI-made designs. Every run is scored on these same {len(designs)}.</small></span>'
            f'<span class="sc"><b>{len(TYPES)}</b><small>design types</small></span><span class="sc"><b>{len(styles)}</b><small>styles</small></span></button></div>'
            '<div class="body" hidden><p class="sub">Click a design to see the prompt that made it. The tagger sees only the image, never that prompt, the type or the style.</p>'
            '<div class="scroll"><table class="gal"><thead><tr><th></th>' + "".join(f'<th class="t">{s.capitalize()}</th>' for s in styles) + "</tr></thead><tbody>"
            + "".join(f'<tr><th scope="row">{t.capitalize()}</th>' + "".join(f"<td>{pics(t, s)}</td>" for s in styles) + "</tr>" for t in TYPES)
            + '</tbody></table></div><div class="panel" hidden></div></div></section>')


def blocks(prompt: str) -> list[str]:
    """The prompt's paragraphs and bullets, each unwrapped to one line."""
    parts = re.split(r"\n\s*\n|\n(?=\s*(?:- |\d+\. ))", prompt.strip())
    return [re.sub(r"\s+", " ", x).strip() for x in parts]


def prompt_text(run: Path) -> str:
    name = json.loads((run / "run.json").read_text())["prompt"]
    return next(f for d in ("shared/baseline_v3", "second_try/step1_generate/prompts") if (f := Path(d, f"{name}.txt")).exists()).read_text()


def prompt_changes(a: str, b: str) -> list[list[str]]:
    """[what A says, what B says] for each part that differs; empty when a part is new or gone."""
    x, y, out = blocks(a), blocks(b), []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
        if op != "equal":
            old, new = x[i1:i2], y[j1:j2]
            out += [[old[k] if k < len(old) else "", new[k] if k < len(new) else ""] for k in range(max(len(old), len(new)))]
    return out


def data(r: dict, prev: dict | None) -> dict:
    """What the script needs to draw the details of one run."""
    designs = {}
    for d in sorted(r["g"], key=lambda d: (TYPES.index(d.split("/")[0]), int(d.split("/")[1]))):
        L = r["items"][d]["listing"]
        designs[d] = {"title": L["title"], "why": r["why"][d], "said": {c: r["g"][d][c]["reason"] for c in r["why"][d]}, "tags": L["tags"], "description": L["description"]}
    return {"label": label(r["name"]), "designs": designs, "before": prev and {d: {c: {x: len(ts) for x, ts in f.items()} for c, f in w.items()} for d, w in prev["why"].items()}}


def thumb(path: str) -> str:
    b = io.BytesIO()
    Image.open(path).convert("RGB").save(b, "JPEG", quality=85)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


CSS = """
:root{color-scheme:light;--bg:#fff;--ink:#191919;--ink2:#5f5f5f;--line:#e4e4e4;--bar:#257de0;--good:#006c10;--bad:#b92c2d;--mark:#fde3d3;
--s0:#f3f3f3;--s1:#cce3fd;--s2:#9dc8f7;--s3:#6aabf1;--s4:#338ced;--s5:#2370cd;--s6:#0f4a96;--t1:#191919;--t2:#191919;--t3:#191919;--t4:#191919;--t5:#fff;--t6:#fff}
@media(prefers-color-scheme:dark){:root{color-scheme:dark;--bg:#191919;--ink:#efefef;--ink2:#a6a6a6;--line:#383838;--bar:#338ced;--good:#0aac23;--bad:#eb6263;--mark:#63351c;
--s0:#252525;--s1:#0e3d7e;--s2:#0f4a96;--s3:#1757ac;--s4:#2370cd;--s5:#519ced;--s6:#9dc8f7;--t1:#fff;--t2:#fff;--t3:#fff;--t4:#fff;--t5:#191919;--t6:#191919}}
*{box-sizing:border-box}body{margin:0 auto;max-width:1040px;padding:28px 24px 80px;background:var(--bg);color:var(--ink);font:15px/1.5 -apple-system,system-ui,sans-serif}
h1{font-size:24px;line-height:1.25;margin:0}
h2{font-size:19px;margin:24px 0 2px}h3{font-size:16px;line-height:1.35;margin:0}.tr{display:flex;align-items:center;gap:8px;width:100%;height:50px;padding:6px 8px;border:1px solid var(--line);border-radius:4px;background:none;font-size:14px;text-align:left}button.tr:hover{border-color:var(--ink)}.bars{display:flex;align-items:flex-end;gap:2px;height:34px;flex:1 1 0;min-width:0}.bars i{flex:1 1 0;max-width:10px;min-width:2px;min-height:1px;background:var(--s2);border-radius:2px 2px 0 0}.bars .last{background:var(--bar)}.ch{white-space:nowrap;line-height:1.25;font-variant-numeric:tabular-nums}.ch b{display:block;font-weight:600}.ch span{font-size:12px;color:var(--ink2)}.ch .up{color:var(--good)}.ch .down{color:var(--bad)}.all th,.all td{padding-top:10px!important}
#cmp .heat tbody th{width:190px}.run{border-top:1px solid var(--line)}.run:last-of-type{border-bottom:1px solid var(--line)}.head{display:flex;align-items:center;gap:14px}.tog{flex:1;display:grid;grid-template-columns:minmax(0,1fr) 110px 110px 16px;gap:16px;align-items:center;border:0;background:none;padding:14px 0;text-align:left}.tog::after{content:"";width:8px;height:8px;border:solid var(--ink2);border-width:0 2px 2px 0;transform:rotate(45deg);justify-self:center}.tog[aria-expanded=true]::after{transform:rotate(225deg)}.tog:hover .nm b{text-decoration:underline;text-underline-offset:3px}.nm b{font-size:17px}.sc b{font-size:17px;font-variant-numeric:tabular-nums}.sc small{display:block}.body{padding:0 0 28px}.body h3{margin:6px 0 0}
.designs{border-top:1px solid var(--line);margin-bottom:32px;border-bottom:1px solid var(--line)}.gal{min-width:700px;table-layout:fixed}.gal tbody th{font-size:14px}.gal thead th:first-child{width:96px}.gal td{padding:3px}.pic{border:0;padding:0;background:none;display:block;width:100%;border-radius:6px}.pic img{display:block;width:100%;height:auto;border-radius:6px}.pic:hover{outline:2px solid var(--ink);outline-offset:1px}.big{display:grid;grid-template-columns:294px minmax(0,1fr);gap:24px}.big img{width:294px;max-width:100%;border-radius:6px;display:block}.big p{margin:0 0 8px;max-width:60ch}.lk{font-size:14px;color:var(--ink2)}.pr{margin-top:8px;white-space:pre-wrap;font-size:14px;background:var(--s0);border-radius:6px;padding:12px 14px;max-width:72ch}
.pair{display:flex;gap:6px}.pk{width:32px;height:32px;border:1px solid var(--line);border-radius:6px;background:none;font-weight:600}.pk:hover{border-color:var(--ink)}.pk[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}#cmp{margin-top:36px}
.diff{display:grid;grid-template-columns:1fr 1fr;gap:8px 20px;font-size:14px}.diff div{padding:8px 10px;background:var(--s0);border-radius:6px}.diff b{font-size:13px}details.pd{margin:18px 0 0}.pd>summary{margin-bottom:10px;text-decoration:underline;text-decoration-color:var(--line);text-underline-offset:3px}.chg{display:grid;grid-template-columns:44px minmax(0,1fr);gap:4px 10px;align-items:center;font-size:14px;margin:6px 0}.chg img{width:44px;height:44px;border-radius:4px;display:block}
.sub,.meta{color:var(--ink2);margin:0 0 14px}.meta{font-size:13px;margin:2px 0 8px}
small{display:block;font-size:13px;font-weight:400;color:var(--ink2);line-height:1.4}.bar small{display:inline}
.was{display:block;font-size:12px;font-weight:400;color:var(--ink2)}.sq .was{color:inherit;line-height:1}.bar .was{display:inline;margin-left:8px}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%}th{text-align:left;font-weight:600;vertical-align:middle}thead th{font-size:13px;padding:0 4px 8px 0;vertical-align:bottom}thead .t,.num{text-align:center}
.heat{min-width:780px}.heat tbody th{padding:6px 16px 6px 0;width:290px}.heat td{padding:1px}.num{font-variant-numeric:tabular-nums}.id{font-size:12px;font-weight:400;color:var(--ink2)}
.sq{display:flex;flex-direction:column;align-items:center;justify-content:center;width:100%;height:50px;border:0;border-radius:4px;font:600 16px/1.2 inherit;font-family:inherit;font-size:16px;font-weight:600}
button{font:inherit;color:inherit;cursor:pointer}.sq.s0{background:var(--s0);color:var(--ink2);font-weight:400}
.s0{background:var(--s0)}.s1{background:var(--s1);color:var(--t1)}.s2{background:var(--s2);color:var(--t2)}.s3{background:var(--s3);color:var(--t3)}.s4{background:var(--s4);color:var(--t4)}.s5{background:var(--s5);color:var(--t5)}.s6{background:var(--s6);color:var(--t6)}
button.sq:hover,button:focus-visible,.on{outline:2px solid var(--ink);outline-offset:1px}.key{display:flex;align-items:center;gap:2px;justify-content:flex-end;font-size:12px;color:var(--ink2);margin:8px 0 0}.key i{width:22px;height:10px;border-radius:2px}.key i:first-of-type{margin-left:6px}.key i:last-of-type{margin-right:6px}
.open:not(.sq),.row{border:0;background:none;padding:0;text-align:inherit;font-weight:inherit;text-decoration:underline;text-decoration-color:var(--line);text-underline-offset:3px}.open:hover,.row:hover{text-decoration-color:var(--ink)}
.panel{border-top:1px solid var(--line);margin-top:28px;padding-top:20px;outline:0}.ph{display:flex;justify-content:space-between;align-items:baseline;gap:16px}.ph h2{margin:0}h3{margin:24px 0 4px}
.why td,.why th{padding:8px 8px 8px 0;border-top:1px solid var(--line);font-weight:400}.why thead th{border:0;font-size:13px;color:var(--ink2)}.why tbody th{width:46%}.why input{float:left;margin:4px 10px 0 0;width:16px;height:16px;accent-color:var(--bar)}.why th small{margin-left:26px}.aim{max-width:640px;margin:6px 0 24px}.aim th,.aim td{padding:8px 12px 8px 0;border-top:1px solid var(--line);font-weight:400}.aim th small{display:inline;margin-left:6px}.aim td{white-space:nowrap;width:170px;color:var(--ink2);font-variant-numeric:tabular-nums}.aim b{color:var(--ink)}.aim .up{color:var(--good)}.aim .down{color:var(--bad)}.nm .gl{margin-top:4px}.nm .gl b{font-size:14px;font-weight:600;color:var(--ink);text-decoration:none!important}.nm .gl .up{color:var(--good)}.nm .gl .down{color:var(--bad)}
.worst{max-width:900px;margin:8px 0 10px}.wh,.wp>summary{display:grid;grid-template-columns:26px minmax(0,1fr) 190px 150px;gap:14px;align-items:center}.wh{font-size:13px;color:var(--ink2);padding:0 0 6px}.wp{border-top:1px solid var(--line)}.wp>summary{padding:9px 0;list-style:none}.wp>summary::-webkit-details-marker{display:none}.wp>summary:hover b{text-decoration:underline;text-underline-offset:3px}.wp[open]>summary{background:var(--s0)}.rk{color:var(--ink2);font-variant-numeric:tabular-nums;text-align:right}.fx{font-size:14px;font-variant-numeric:tabular-nums;color:var(--ink2)}.fx b{color:var(--good)}.fx .sub{margin:0;font-size:13px}.wp .more{padding:6px 0 12px 40px}.all>summary{margin:10px 0 4px}
.sum{margin:12px 0 0}.mv{max-width:720px;margin:10px 0}.mv td{width:25%}.list p{margin:4px 0}
.bar{display:flex;align-items:center;gap:8px;font-weight:600}.bar i{display:block;height:14px;background:var(--bar);border-radius:0 4px 4px 0}.bar span{white-space:nowrap}
.d{border-top:1px solid var(--line)}.d>summary{display:grid;grid-template-columns:88px minmax(0,1fr);gap:16px;align-items:center;padding:10px 0;list-style:none;color:var(--ink);font-size:15px}.d>summary::-webkit-details-marker{display:none}.d>summary b{font-weight:600;display:block}.d img{border-radius:6px;display:block;width:88px;height:88px}.d[open] img{width:200px;height:200px}.d[open]>summary{grid-template-columns:200px minmax(0,1fr)}.more{padding:0 0 16px}
ul{margin:0 0 8px;padding:0;list-style:none}mark{background:var(--mark);color:inherit;border-radius:3px;padding:0 4px}summary{cursor:pointer}.more p{margin:6px 0;max-width:72ch;font-size:14px}
.close{border:1px solid var(--line);background:var(--bg);color:var(--ink);border-radius:6px;padding:4px 10px;font:inherit}
@media(max-width:620px){body{padding:20px 16px 60px}.d[open]>summary{grid-template-columns:1fr}.tog{grid-template-columns:minmax(0,1fr) 70px 60px 12px;gap:10px}.diff,.big{grid-template-columns:1fr}}
"""
JS = """
const esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])),plural=(n,w)=>`${n} ${w}${n==1?'':'s'}`,marks=ts=>ts.map(t=>`<mark>${esc(t)}</mark>`).join(', ');
const cause=x=>CAUSES[x]||[x.slice(0,2),'Not sorted yet',''],cap=t=>t[0].toUpperCase()+t.slice(1);
document.querySelectorAll('img[data-d]').forEach(i=>i.src=IMG[i.dataset.d]);
document.querySelectorAll('.run').forEach(s=>{
 const R=DATA[s.dataset.run],panel=s.querySelector('.panel');let from=null;
 function close(){panel.hidden=true;s.querySelectorAll('.on').forEach(b=>b.classList.remove('on'));if(from)from.focus({preventScroll:true});from=null}
 function open(btn){
  if(btn===from)return close();
  from=btn;s.querySelectorAll('.on').forEach(b=>b.classList.remove('on'));btn.classList.add('on');
  const C=btn.dataset.check,T=btn.dataset.type,inT=d=>!T||d.startsWith(T+'/'),checks=w=>Object.keys(w).filter(c=>!C||c==C);
  const all=Object.keys(R.designs).filter(inT),ids=all.filter(d=>checks(R.designs[d].why).length),by={};
  ids.forEach(d=>checks(R.designs[d].why).forEach(c=>Object.entries(R.designs[d].why[c]).forEach(([x,ts])=>{(by[x]??={d:[],n:0}).d.push(d);by[x].n+=ts.length})));
  const old=x=>{const o={d:0,n:0};Object.entries(R.before||{}).forEach(([d,w])=>inT(d)&&Object.values(w).forEach(f=>{if(x in f){o.d++;o.n+=f[x]}}));return R.before?o:null};
  if(R.before&&!Object.keys(by).some(x=>x.endsWith('?')))Object.entries(R.before).forEach(([d,w])=>inT(d)&&checks(w).forEach(c=>Object.keys(w[c]).forEach(x=>by[x]??={d:[],n:0})));
  const rows=Object.entries(by).sort((a,b)=>b[1].d.length-a[1].d.length||b[1].n-a[1].n);
  const where=[C&&CHECKS[C],T&&cap(T)].filter(Boolean).join(', ');
  panel.innerHTML=`<div class="ph"><h2>${where}: ${ids.length} of ${all.length} fail</h2><button class="close">Close</button></div>
   <h3>Why</h3><table class="why"><tbody>${rows.map(([x,o])=>{const b=CAUSES[x]?old(x):null;return `<tr><th scope="row"><input type="checkbox" value="${x}" aria-label="Fix: ${esc(cause(x)[1])}"><button class="row" data-cause="${x}">${esc(cause(x)[1])}</button>${C?'':` <span class="id">${cause(x)[0]}</span>`}<small>${esc(cause(x)[2])}</small></th><td><div class="bar"><i style="width:${o.d.length/all.length*70}%"></i><span>${plural(o.d.length,'design')}${o.n?` <small>${plural(o.n,'tag')}</small>`:''}${b===null||b.d==o.d.length&&b.n==o.n?'':`<span class="was">was ${plural(b.d,'design')}${b.n?`, ${plural(b.n,'tag')}`:''}</span>`}</span></div></td></tr>`}).join('')}</tbody></table>
   <p class="sum sub" aria-live="polite"></p><h3 class="dh"></h3><div class="list"></div>`;
  const list=panel.querySelector('.list'),dh=panel.querySelector('.dh'),sum=panel.querySelector('.sum');
  function designs(x){const some=x?by[x].d:ids;dh.textContent=x?`${plural(some.length,'design')}: ${cause(x)[1].toLowerCase()}`:'Designs that fail';
   list.innerHTML=some.map(d=>{const D=R.designs[d],rest=Object.keys(D.why).filter(c=>!checks(D.why).includes(c)),bad=new Set(Object.values(D.why.D1||{}).flat());
    return `<details class="d"><summary><img src="${IMG[d]}" alt=""><span><b>${esc(D.title)}</b>${checks(D.why).flatMap(c=>Object.entries(D.why[c])).map(([y,ts])=>ts.length?`${esc(cause(y)[1])}: ${marks(ts)}`:esc(cause(y)[1])).join('<br>')}</span></summary><div class="more">
     ${checks(D.why).map(c=>`<p><b>The judge on ${CHECKS[c].toLowerCase()}:</b> ${esc(D.said[c])}</p>`).join('')}${rest.length?`<p><b>Also fails:</b> ${rest.map(c=>CHECKS[c].toLowerCase()).join('; ')}</p>`:''}
     ${Object.entries(D.tags).map(([k,ts])=>`<p><b>${cap(k.replace('_',' '))}:</b> ${ts.map(t=>bad.has(t)?`<mark>${esc(t)}</mark>`:esc(t)).join(', ')}</p>`).join('')}<p><b>Description:</b> ${esc(D.description)}</p></div></details>`}).join('')}
  function fix(){const on=new Set([...panel.querySelectorAll('input:checked')].map(b=>b.value)),ok=f=>Object.keys(f).every(x=>on.has(x));
   if(!on.size)return sum.textContent='Tick causes to see what fixing them would gain, or click one to see only its designs.';
   const n=ids.filter(d=>checks(R.designs[d].why).every(c=>ok(R.designs[d].why[c]))).length;
   sum.textContent=`If fully fixed, ${n} of these ${ids.length} would pass${C?` ${CHECKS[C].toLowerCase()}`:' everything'}.`}
  panel.querySelectorAll('input').forEach(b=>b.onchange=fix);
  panel.querySelectorAll('.row').forEach(b=>b.onclick=()=>{const was=b.classList.contains('on');panel.querySelectorAll('.row.on').forEach(x=>x.classList.remove('on'));if(!was)b.classList.add('on');designs(was?null:b.dataset.cause)});
  panel.querySelector('.close').onclick=close;designs();fix();panel.hidden=false;
  panel.scrollIntoView({block:'nearest',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}
 s.querySelectorAll('.open').forEach(b=>b.onclick=()=>open(b))});
document.querySelectorAll('.tog').forEach(b=>b.onclick=()=>{const o=b.getAttribute('aria-expanded')!='true';b.setAttribute('aria-expanded',o);b.closest('section').querySelector('.body').hidden=!o});
document.querySelectorAll('[data-img]').forEach(i=>i.src=IMG[i.dataset.img]);
{const g=document.querySelector('.designs'),panel=g.querySelector('.panel');let seen=null;
g.querySelectorAll('.pic').forEach(b=>b.onclick=()=>{g.querySelectorAll('.on').forEach(x=>x.classList.remove('on'));if(seen==b){seen=null;panel.hidden=true;return}seen=b;b.classList.add('on');
 const d=b.dataset.design,m=MADE[d],[t,n]=d.split('/'),line=(k,v)=>v?`<p><b>${k}:</b> ${esc(v)}</p>`:'';
 panel.innerHTML=`<div class="ph"><h2>${cap(t)} ${n}</h2><button class="close">Close</button></div><div class="big"><img src="${IMG[d]}" alt=""><div><h3 style="margin-top:0">Made with this prompt</h3>${line('Style',m.style)}${line('For',m.audience)}${line('Drawn',m.motifs)}${line('Colors',m.palette)}${line('Scale',m.scale)}${line('Occasion',m.occasion)}<details><summary class="lk">Full prompt</summary><div class="pr">${esc(m.prompt)}</div></details></div></div>`;
 panel.querySelector('.close').onclick=()=>b.click();panel.hidden=false;panel.scrollIntoView({block:'nearest',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})})}
const P={a:null,b:null},box=document.getElementById('cmp'),TY=TYPES;
const fails=(r,c,t)=>Object.keys(r.designs).filter(d=>(!t||d.startsWith(t+'/'))&&(c?c in r.designs[d].why:Object.keys(r.designs[d].why).length));
function cell(A,B,c,t){const a=fails(A,c,t).length,b=fails(B,c,t).length,n=Object.keys(A.designs).filter(d=>!t||d.startsWith(t+'/')).length,k=a-b;
 const inner=`<span class="bars" aria-hidden="true"><i style="height:${a/n*100}%"></i><i class="last" style="height:${b/n*100}%"></i></span><span class="ch"><b>${a} \u2192 ${b}</b>${k?`<span class="${k>0?'up':'down'}">${Math.abs(k)} ${k>0?'fewer':'more'}</span>`:'<span>same</span>'}</span>`;
 return a||b?`<td><button class="tr" data-check="${c}" data-type="${t}" aria-label="${c?CHECKS[c]:'Any of the 7'}, ${t||'all designs'}: ${a} fail in A, ${b} in B">${inner}</button></td>`:`<td><span class="tr">${inner}</span></td>`}
function compare(){
 if(!P.a||!P.b||P.a==P.b){box.hidden=!(P.a&&P.a==P.b);box.innerHTML='<p class="sub">The same run is picked as A and B. Pick another one.</p>';return}
 const A=DATA[P.a],B=DATA[P.b],ka=Object.keys(A.designs),same=ka.length==Object.keys(B.designs).length&&ka.every(d=>d in B.designs);box.hidden=false;
 const L=`<h2>A: ${esc(A.label)} and B: ${esc(B.label)}</h2>`;
 if(!same){box.innerHTML=L+'<p class="sub">These runs were graded on different designs, so their scores can&rsquo;t be compared.</p>';return}
 const order=Object.keys(CHECKS).sort((x,y)=>fails(A,y,'').length-fails(A,x,'').length),D=DIFFS[P.a+'|'+P.b];
 box.innerHTML=L+`<p class="sub">Designs that fail each check in A, then in B. Fewer is better. Click a check or a box to see which reasons moved.</p>
  <div class="scroll"><table class="heat"><thead><tr><th>Check</th>${TY.map(t=>`<th class="t">${cap(t)}</th>`).join('')}<th class="t">All</th></tr></thead><tbody>
  ${order.map(c=>`<tr><th scope="row">${fails(A,c,'').length+fails(B,c,'').length?`<button class="open" data-check="${c}" data-type="">${CHECKS[c]}</button>`:CHECKS[c]} <span class="id">${c}</span></th>${[...TY,''].map(t=>cell(A,B,c,t)).join('')}</tr>`).join('')}
  <tr class="all"><th scope="row">Any of the 7</th>${[...TY,''].map(t=>cell(A,B,'',t)).join('')}</tr></tbody></table></div><div class="panel" hidden></div>
  <details class="pd"><summary>What changed in the prompt</summary>${D.length?`<div class="diff"><b>A</b><b>B</b>${D.map(([x,y])=>`<div>${x?esc(x):'<i>Not in A</i>'}</div><div>${y?esc(y):'<i>Not in B</i>'}</div>`).join('')}</div>`:'<p>Nothing. Both used the same prompt.</p>'}</details>`;
 const panel=box.querySelector('.panel');let seen=null;
 box.querySelectorAll('button.tr,button.open').forEach(b=>b.onclick=()=>{box.querySelectorAll('.on').forEach(x=>x.classList.remove('on'));if(seen==b){seen=null;panel.hidden=true;return}seen=b;b.classList.add('on');
  const c=b.dataset.check,t=b.dataset.type,a=fails(A,c,t),z=fails(B,c,t),N=ka.filter(d=>!t||d.startsWith(t+'/')).length;
  const reasons=(r,ds)=>{const o={};ds.forEach(d=>Object.entries(r.designs[d].why).forEach(([k,f])=>(!c||k==c)&&Object.entries(f).forEach(([x,ts])=>{(o[x]??={d:[],w:[]}).d.push(d);o[x].w.push(...ts)})));return o};
  const ra=reasons(A,a),rb=reasons(B,z),none={d:[],w:[]},keys=[...new Set([...Object.keys(ra),...Object.keys(rb)])].sort((x,y)=>(rb[y]||none).d.length-(rb[x]||none).d.length||(ra[y]||none).d.length-(ra[x]||none).d.length);
  const move=k=>k?`<span class="${k>0?'up':'down'}">${Math.abs(k)} ${k>0?'fewer':'more'}</span>`:'<span>same</span>';
  const why=(r,d,x)=>Object.entries(r.designs[d].why).filter(([k])=>!c||k==c).flatMap(([k,f])=>Object.entries(f)).filter(([y])=>!x||y==x).map(([y,ts])=>esc(cause(y)[1])+(ts.length?': '+marks(ts):'')).join('; ');
  const part=(h,ds,f)=>ds.length?`<h3>${h} (${ds.length})</h3>${ds.map(d=>`<div class="chg"><img src="${IMG[d]}" alt=""><span><b>${esc(B.designs[d].title)}</b><br>${f(d)}</span></div>`).join('')}`:'';
  const words=(h,ws)=>{const n={};ws.forEach(w=>n[w]=(n[w]||0)+1);const l=Object.entries(n).sort((x,y)=>y[1]-x[1]);return l.length?`<p><b>${h}:</b> ${l.map(([w,k])=>`<mark>${esc(w)}</mark>${k>1?` \u00d7${k}`:''}`).join(', ')}</p>`:''};
  panel.innerHTML=`<div class="ph"><h2>${[c?CHECKS[c]:'Any of the 7',t&&cap(t)].filter(Boolean).join(', ')}: ${a.length} \u2192 ${z.length} of ${N} fail</h2><button class="close">Close</button></div>
   <table class="why mv"><thead><tr><th>Reason</th><th>Designs, A \u2192 B</th><th>Tags, A \u2192 B</th></tr></thead><tbody>${keys.map(x=>{const p=ra[x]||none,q=rb[x]||none;return `<tr><th scope="row"><button class="row" data-cause="${x}" aria-pressed="false">${esc(cause(x)[1])}</button>${c?'':` <span class="id">${cause(x)[0]}</span>`}</th><td><span class="ch"><b>${p.d.length} \u2192 ${q.d.length}</b>${move(p.d.length-q.d.length)}</span></td><td>${p.w.length+q.w.length?`<span class="ch"><b>${p.w.length} \u2192 ${q.w.length}</b>${move(p.w.length-q.w.length)}</span>`:''}</td></tr>`}).join('')}</tbody></table>
   <p class="sub">A design can fail for more than one reason. Click a reason to see its words and designs.</p><div class="list" aria-live="polite"></div>`;
  const list=panel.querySelector('.list');
  const show=x=>{const p=x?(ra[x]||none):{d:a,w:[]},q=x?(rb[x]||none):{d:z,w:[]},fixed=p.d.filter(d=>!q.d.includes(d)),fresh=q.d.filter(d=>!p.d.includes(d)),both=q.d.filter(d=>p.d.includes(d));
   list.innerHTML=(x?`<h3>${esc(cause(x)[1])}</h3>`+words('Gone in B',p.w.filter(w=>!q.w.includes(w)))+words('New in B',q.w.filter(w=>!p.w.includes(w)))+words('In both',q.w.filter(w=>p.w.includes(w))):'')
    +part(x?'No longer has this in B':'Fixed in B',fixed,d=>'In A: '+why(A,d,x))+part(x?'Has this only in B':'New fails in B',fresh,d=>'In B: '+why(B,d,x))+part(x?'Has this in both':'Still failing',both,d=>'In A: '+why(A,d,x)+'<br>In B: '+why(B,d,x))};
  panel.querySelectorAll('.row').forEach(r=>r.onclick=()=>{const on=!r.classList.contains('on');panel.querySelectorAll('.row').forEach(y=>{y.classList.remove('on');y.setAttribute('aria-pressed','false')});if(on){r.classList.add('on');r.setAttribute('aria-pressed','true')}show(on?r.dataset.cause:null)});
  show(null);
  panel.querySelector('.close').onclick=()=>b.click();panel.hidden=false;panel.scrollIntoView({block:'nearest',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})})}
document.querySelectorAll('.pk').forEach(b=>b.onclick=()=>{const k=b.dataset.side;P[k]=P[k]==b.dataset.run?null:b.dataset.run;document.querySelectorAll(`.pk[data-side=${k}]`).forEach(x=>x.setAttribute('aria-pressed',x.dataset.run==P[k]));compare();if(P.a&&P.b)box.scrollIntoView({block:'nearest',behavior:'smooth'})});
"""


def main() -> None:
    folders = [*Path("shared/baseline_v3").glob("tagger_a_v3_*/")] + sorted(Path("second_try/runs").glob("tagger_2_*/"), key=lambda p: p.name[-15:])
    runs = [load(f) for f in folders if list(f.glob("judge_judge_v5_*.json"))]
    seen = set()
    for f in folders:
        TEMP[f.name] = json.loads((f / "run.json").read_text()).get("temperature", 0.7)
        p = (f.name.split("_fal-")[0], TEMP[f.name])
        if p in seen:
            AGAIN.add(f.name)
        seen.add(p)
    runs = [r for r in runs if r["g"].keys() == r["items"].keys() & runs[0]["g"].keys()]  # not one still being graded
    # each run against the one it started from: the run before, or `base` under its aim (v10 started from v8)
    by_name = {r["name"]: r for r in runs}
    pairs = [(r, by_name.get(CAUSES.get("aims", {}).get(r["name"], {}).get("base"), runs[i - 1] if i else None)) for i, r in enumerate(runs)]
    several = len(runs) > 1
    # shown in run order, except a run again sits right under the earlier run of the same prompt (v11 again under v11);
    # each still compared with the run it was compared with in run order, and the newest run is the one opened
    shown = []
    for r, prev in pairs:
        same = [i for i, (x, _) in enumerate(shown) if (x["name"].split("_fal-")[0], TEMP[x["name"]]) == (r["name"].split("_fal-")[0], TEMP[r["name"]])]
        shown.insert(same[-1] + 1 if r["name"] in AGAIN and same else len(shown), (r, prev))
    rows = "".join(row(r, prev, r is runs[-1], several) for r, prev in shown)
    help_ = "Open a run to see where it fails. " + ("Press A on one run and B on another to compare them." if several else "After the next run, you can also compare two runs side by side.")
    images = {d: r["items"][d]["image"] for r in runs for d in r["g"]}
    tested = {d: made(images[d]) for d in sorted(runs[0]["g"], key=lambda d: (TYPES.index(d.split("/")[0]), int(d.split("/")[1])))}
    js = {"IMG": {d: thumb(i) for d, i in images.items()}, "MADE": tested, "DATA": {r["name"]: data(r, prev) for r, prev in pairs}, "CAUSES": CAUSES["causes"],
          "CHECKS": {c: v[0] for c, v in CHECKS.items()}, "TYPES": TYPES,
          "DIFFS": {f'{a["name"]}|{b["name"]}': prompt_changes(a["prompt"], b["prompt"]) for a in runs for b in runs if a is not b}}
    consts = "".join(f"const {k}={json.dumps(v)};" for k, v in js.items()).replace("</", "<\\/")
    OUT.write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Tagger results</title><style>{CSS}</style><h1>Tagger results</h1>'
                   + f'<p class="sub">{help_}</p>' + gallery(tested) + rows + f'<div id="cmp" hidden></div><script>{consts}{JS}</script></html>')
    for r in runs:
        left = Counter(t for w in r["why"].values() for c, f in w.items() for x, ts in f.items() if x.endswith("?") for t in (ts or [c]))
        print(label(r["name"]), f"{len(r['g'])} designs,", f"not sorted yet: {dict(left)}" if left else "all failures sorted")
    print("->", OUT)


if __name__ == "__main__":
    main()
