#!/usr/bin/env python3
"""Round-trip helper for Experiment 3 (Phase 2 -> AI Phase 1 vs. human Phase 1).

  roundtrip.py prepare  --db SQLITE --refs "Ruth 2:5" "Genesis 6:16" [--out packets.json]
      Blind packets: parsed Phase 2 tree + referents only. The human Phase 1 is NOT included.

  roundtrip.py evaluate --db SQLITE --ai ai_phase1.json [--out report.json] [--md report.md]
      ai_phase1.json is {"Ruth 2:5": "<AI Phase 1 text>", ...}. For each verse it runs /check on the AI text
      and on the human Phase 1 from the database, compares the two back-translations, and writes a
      report with a PRELIMINARY flag. Claude then confirms or overrides each flag (see SKILL.md).
"""
import argparse, json, re, sqlite3, sys, os, difflib, collections
import concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import parse_phase2 as P
import tabitha_check as T

def verse(con, ref):
    row = P.get_verse(con, ref)
    if not row: raise SystemExit(f'No such verse: {ref}')
    return row

def cmd_prepare(a):
    con = sqlite3.connect(a.db); F = P.load_features(con); out = []
    for ref in a.refs:
        sem, _p1, st = verse(con, ref)
        r = P.parse(sem, F)
        out.append({"ref": ref, "status": st, "referents": r["referents"], "parse_errors": r["errors"],
                    "tree": "\n".join(P.render_tree(r["tree"], terse=True))})
    json.dump(out, open(a.out, "w"), indent=1, ensure_ascii=False); print(f"wrote {a.out} ({len(out)} verses)")

NUM = re.compile(r"\d+(?:\.\d+)?")
WORD = {"zero":"0","one":"1","two":"2","three":"3","four":"4","five":"5","six":"6","seven":"7","eight":"8","nine":"9","ten":"10",
        "eleven":"11","twelve":"12","forty":"40","fifty":"50","hundred":"100"}

def norm(bt):
    """Lowercase, drop punctuation and quote marks, keep <<implicit>> spans separately, map number words to digits."""
    bt = bt or ""
    implicit = re.findall(r"<<(.*?)>>", bt)
    plain = re.sub(r"<<|>>|<|>", " ", bt.lower())
    plain = re.sub(r"[^\w\s.']", " ", plain)
    toks = [WORD.get(t, t) for t in re.findall(r"[\w']+(?:\.\d+)?|\.\d+", plain)]
    return toks, implicit

def preflag(ai_bt, hu_bt):
    ta, ia = norm(ai_bt); th, ih = norm(hu_bt)
    if ta == th: return "Match", 1.0, "Back-translations identical after normalisation."
    sm = difflib.SequenceMatcher(None, ta, th).ratio()
    only_ai, only_hu = collections.Counter(ta) - collections.Counter(th), collections.Counter(th) - collections.Counter(ta)
    na = {t for t in only_ai if NUM.fullmatch(t)} ; nh = {t for t in only_hu if NUM.fullmatch(t)}
    if na or nh: return "True Discrepancy (candidate)", sm, f"Numbers differ: AI {sorted(na)} vs human {sorted(nh)}."
    if (len(ia) != len(ih)) and sm >= 0.8: return "Missing Implicit Info (candidate)", sm, "Implicit (<<...>>) content differs."
    if sm >= 0.85: return "Stylistic Variation (candidate)", sm, "Mostly the same words; check word order and function words."
    return "Needs review", sm, f"Only in AI: {sorted(only_ai)[:8]}; only in human: {sorted(only_hu)[:8]}."

def cmd_evaluate(a):
    con = sqlite3.connect(a.db); ai = json.load(open(a.ai)); refs = list(ai)
    def one(ref):
        _sem, human, st = verse(sqlite3.connect(a.db), ref)
        ra, rh = T.check(ai[ref]), T.check(human)
        rec = {"ref": ref, "ai_phase1": ai[ref], "human_phase1": human}
        for k, r in (("ai", ra), ("human", rh)):
            rec[k + "_status"] = r.get("status", "http_error"); rec[k + "_bt"] = r.get("back_translation", "")
            rec[k + "_problems"] = T.messages(r) if "error" not in r else [{"message": r["error"]}]
        rec["flag"], rec["similarity"], rec["why"] = preflag(rec["ai_bt"], rec["human_bt"])
        rec["similarity"] = round(rec["similarity"], 3)
        return rec
    with cf.ThreadPoolExecutor(4) as ex: res = list(ex.map(one, refs))
    json.dump(res, open(a.out, "w"), indent=1, ensure_ascii=False)
    if a.md:
        with open(a.md, "w") as f:
            f.write("| Verse | Preliminary flag | Similarity | AI back-translation | Human back-translation | Why |\n|---|---|---|---|---|---|\n")
            for r in res:
                c = lambda s: (s or "").replace("|", "\\|").replace("\n", " ")
                f.write(f"| {r['ref']} | {r['flag']} | {r['similarity']} | {c(r['ai_bt'])} | {c(r['human_bt'])} | {c(r['why'])} |\n")
    print(collections.Counter(r["flag"] for r in res))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare"); p.add_argument("--db", required=True); p.add_argument("--refs", nargs="+", required=True); p.add_argument("--out", default="packets.json")
    e = sub.add_parser("evaluate"); e.add_argument("--db", required=True); e.add_argument("--ai", required=True); e.add_argument("--out", default="report.json"); e.add_argument("--md")
    a = ap.parse_args(); {"prepare": cmd_prepare, "evaluate": cmd_evaluate}[a.cmd](a)
