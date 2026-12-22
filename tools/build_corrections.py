#!/usr/bin/env python3
"""Build docs/corrections.html (the "Suggested changes" page) from data/suggestions/*.json.
Run from the repo root:  python3 tools/build_corrections.py
No Bible text is written to the page: assets/corrections.js loads each NIV verse from API.Bible when
its row is opened, shows the copyright notice, and reports the view to FUMS."""
import glob, html, json, re

BOOKS = dict(re.findall(r"(\w{3}) ([^|]+)", (
    "GEN Genesis|EXO Exodus|LEV Leviticus|NUM Numbers|DEU Deuteronomy|JOS Joshua|JDG Judges|RUT Ruth|"
    "1SA 1 Samuel|2SA 2 Samuel|1KI 1 Kings|2KI 2 Kings|1CH 1 Chronicles|2CH 2 Chronicles|EZR Ezra|NEH Nehemiah|"
    "EST Esther|JOB Job|PSA Psalms|PRO Proverbs|ECC Ecclesiastes|SNG Song of Songs|ISA Isaiah|JER Jeremiah|"
    "LAM Lamentations|EZK Ezekiel|DAN Daniel|HOS Hosea|JOL Joel|AMO Amos|OBA Obadiah|JON Jonah|MIC Micah|"
    "NAM Nahum|HAB Habakkuk|ZEP Zephaniah|HAG Haggai|ZEC Zechariah|MAL Malachi|MAT Matthew|MRK Mark|LUK Luke|"
    "JHN John|ACT Acts|ROM Romans|1CO 1 Corinthians|2CO 2 Corinthians|GAL Galatians|EPH Ephesians|"
    "PHP Philippians|COL Colossians|1TH 1 Thessalonians|2TH 2 Thessalonians|1TI 1 Timothy|2TI 2 Timothy|"
    "TIT Titus|PHM Philemon|HEB Hebrews|JAS James|1PE 1 Peter|2PE 2 Peter|1JN 1 John|2JN 2 John|3JN 3 John|"
    "JUD Jude|REV Revelation")))
CODES = {name: code for code, name in BOOKS.items()} | {"Psalm": "PSA"}
TEMPLATE = "tools/templates/song-of-songs.html"

CSS = """
.app{display:flex;align-items:flex-start;min-height:100vh}
.side{position:sticky;top:0;flex:0 0 190px;padding:28px 12px;display:flex;flex-direction:column;gap:8px;border-right:1px solid var(--line);min-height:100vh;background:var(--panel)}
.side .t{font-size:.7rem;text-transform:uppercase;letter-spacing:.06em;color:var(--mute);margin:0 8px 4px}
.side a{padding:9px 12px;border-radius:8px;color:var(--ink);text-decoration:none;font-weight:600;font-size:.95rem;border:1px solid transparent}
.side a:hover{border-color:var(--line)}
.side a[aria-current]{background:var(--accent);color:#fff}
.main{flex:1;min-width:0}
.main header,.main section,.main footer{max-width:1100px}
.find{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin:0 0 8px}
.find input{font:inherit;color:var(--ink);background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:8px 12px;width:min(320px,100%)}
.find output{color:var(--mute);font-size:.9rem}
h2{font-variant-numeric:tabular-nums;margin-top:28px}
.sys{color:var(--mute);font-size:.9rem;margin:4px 0 10px;max-width:90ch;overflow-wrap:anywhere}
details{background:var(--panel);border:1px solid var(--line);border-radius:8px;margin:8px 0}
summary{cursor:pointer;padding:10px 14px;font-weight:600}
summary:focus-visible,.find input:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
summary .st8{float:right;font-weight:400;font-size:.85rem;color:var(--mute)}
.in{padding:0 14px 14px;display:flex;flex-direction:column;gap:14px;overflow-wrap:anywhere}
.lb{font-size:.72rem;text-transform:uppercase;letter-spacing:.05em;color:var(--mute);margin:0 0 4px}
.niv{font-family:var(--body);font-size:1.05rem;margin:0}
.cr{color:var(--mute);font-size:.78rem;margin:4px 0 0}
.cr a,footer a{color:var(--accent)}
.enc{line-height:1.7}
.ch{border-left:3px solid var(--line);padding-left:12px;margin:0 0 12px}
.ch p{margin:0 0 4px}
.ch code{font-family:var(--mono);font-size:.82rem}
.ch .rs,.nt2{font-size:.9rem;color:var(--mute);margin:0}
[hidden]{display:none!important}
@media (max-width:760px){.app{flex-direction:column}.side{position:static;flex:none;flex-direction:row;flex-wrap:wrap;min-height:0;width:100%;border-right:0;border-bottom:1px solid var(--line);padding:12px 16px}.side .t{display:none}summary .st8{float:none;display:block}}
"""


def e(s):
    return html.escape(str(s), quote=True)


def verse_id(ref):
    m = re.fullmatch(r"(.+) (\d+):(\d+)", ref.strip())
    if not m or m.group(1) not in CODES:
        raise SystemExit(f"Unrecognised reference {ref!r}")
    return f"{CODES[m.group(1)]}.{m.group(2)}.{m.group(3)}"


def count(n, noun):
    return f"{n} {noun}{'' if n == 1 else 's'}"


def correction(c):
    before = [count(c[k], noun) for k, noun in (("original_errors", "error"), ("original_warnings", "warning")) if c.get(k)]
    status = (f"was {', '.join(before)}; " if before else "") + f"now {c.get('suggested_status', 'unknown')}"
    changes = "".join(
        f'<div class="ch"><p><b>Was</b> <code>{e(x["was"])}</code></p><p><b>Now</b> <code>{e(x["now"])}</code></p>'
        f'<p class="rs">{e(x["reason"])}</p></div>' for x in c.get("changes", []))
    ai = c.get("ai_assist") or {}
    parts = [
        '<div><p class="lb">NIV</p><p class="niv" aria-live="polite">Loading from API.Bible…</p><p class="cr"></p></div>',
        f'<div><p class="lb">Suggested Phase 1 encoding</p><div class="enc">{e(c["suggested"])}</div></div>',
    ]
    if changes: parts.append(f'<div><p class="lb">Was / Now / Reason</p>{changes}</div>')
    if c.get("note"): parts.append(f'<div><p class="lb">Notes</p><p class="nt2">{e(c["note"])}</p></div>')
    if ai.get("phase_1"):
        parts.append(f'<div><p class="lb">TaBiThA-AI draft (check: {e(ai.get("check_status") or "not recorded")})</p>'
                     f'<div class="enc">{e(ai["phase_1"])}</div></div>')
    return (f'<details data-verse="{verse_id(c["ref"])}" data-ref="{e(c["ref"].lower())}">'
            f'<summary>{e(c["ref"])} <span class="st8">{e(status)}</span></summary><div class="in">{"".join(parts)}</div></details>')


def build():
    runs = [json.load(open(p, encoding="utf-8")) for p in glob.glob("data/suggestions/*.json")]
    runs = sorted((r for r in runs if r.get("corrections")), key=lambda r: r["date"], reverse=True)
    total = sum(len(r["corrections"]) for r in runs)
    sections = "\n".join(
        f'<section><h2>{e(r["date"].replace("T", " "))}{" UTC" if "T" in r["date"] else ""}</h2>'
        + (f'<p class="sys">{e(r["systemic_note"])}</p>' if r.get("systemic_note") else "")
        + "".join(map(correction, r["corrections"])) + "</section>" for r in runs)
    tpl = open(TEMPLATE, encoding="utf-8").read()
    css = tpl[tpl.index("<style>") + 7:tpl.index("</style>")]
    head = tpl[:tpl.index("<style>")].replace("Song of Songs Phase 1 Encoding", "Suggested changes to Phase 1 encodings")
    page = f"""{head}<style>{css}{CSS}</style>
</head>
<body>
<div class="app"><aside class="side" aria-label="Pages"><div class="t">Book</div><a href="index.html#sos-ch1">Song of Songs</a><a href="index.html#ps-ch1">Psalms</a><a href="index.html#is-ch36">Isaiah</a><div class="t">Review</div><a href="corrections.html" aria-current="page">Suggested changes</a></aside>
<div class="main"><header><h1>Suggested changes</h1>
<p class="lead">{total} proposed corrections from {len(runs)} checking runs, newest first. Open a verse to see its NIV text beside the suggested encoding.</p>
<div class="find"><input id="find" type="search" placeholder="Find a verse, e.g. Genesis 26" aria-label="Find a verse"><output id="found"></output></div></header>
{sections}
<footer><p>Scripture is loaded live from <a href="https://api.bible">API.Bible</a> when you open a verse, and is not stored on this site.</p><p id="copyright"></p></footer>
</div></div>
<script src="https://pkg.api.bible/fumsV3.min.js"></script><script>window.fums=window.fums||function(){{(window.fums.q=window.fums.q||[]).push(arguments)}};</script>
<script src="assets/config.js"></script><script src="assets/corrections.js"></script>
</body>
</html>
"""
    open("docs/corrections.html", "w", encoding="utf-8").write(page)
    print(f"built docs/corrections.html: {total} corrections from {len(runs)} runs")


if __name__ == "__main__":
    build()
