#!/usr/bin/env python3
"""Parse TBTA/TaBiThA Phase 2 (semantic_encoding) into a tree and render it readably.

Usage:
  parse_phase2.py DB_SQLITE "Book ch:v" [--json|--flat|--tree] [--all-features] [--with-human] [--terse]
  parse_phase2.py DB_SQLITE --validate [--status "Ready to Translate"]
"""
import re, sys, json, sqlite3

TOK = re.compile(r'~\\wd ~\\tg ([^\s~]*) ?~\\lu (.*?)(?=~\\wd|$)', re.S)
CAT = {'c':'Clause','n':'Noun Phrase','v':'Verb Phrase','j':'Adjective Phrase','d':'Adverb Phrase',
       'N':'Noun','V':'Verb','A':'Adjective','P':'Adposition','C':'Conjunction','a':'Adverb','r':'Particle','p':'Phrasal'}
LABEL = {'c':'Clause','n':'NP','v':'VP','j':'AdjP','d':'AdvP','N':'noun','V':'verb','A':'adj','P':'adp',
         'C':'conj','a':'adv','r':'particle','p':'phrasal','.':'punct','R':'marker'}
PREFIX = {'N':3}  # word tags: sense (digit+letter), nouns also a referent index digit
PHRASE = set('cnvjd')
OPEN = {'{':'}', '[':']', '(':')'}
# decoded values that carry no information worth showing in the compact view
QUIET = {'Unspecified','Not Applicable','No','Not in a Sequence','Affirmative','Indicative','No Degree',
         'Singular','Third','Noun','Declarative','Implicit','Spare'}

def load_features(con):
    feats = {}
    for cat, feat, pos, code, val in con.execute("select category,feature,position,code,value from Features"):
        d = feats.setdefault((cat, pos), {'name': feat, 'codes': {}})
        d['codes'][code] = val
    return feats

def decode(kind, tag, feats, verbose=False):
    """Return (sense, referent, {feature: value}) for a tag like N-1A1SDAnS3NN........"""
    body = tag.split('-', 1)[1] if '-' in tag else ''
    sense = ref = None
    if kind in 'NVAPCar p'.replace(' ', ''):
        n = PREFIX.get(kind, 2)
        pre, body = body[:n], body[n:]
        sense = pre[:2]
        ref = (str(int(pre[2:], 36)) if pre[2:] else None)
    out = {}
    cat = CAT.get(kind)
    for i, ch in enumerate(body, 1):
        f = feats.get((cat, i))
        if not f or f['name'].startswith('Spare'):
            continue
        val = f['codes'].get(ch, '?' + ch)
        if not verbose and (val in QUIET or ch == '.'):
            continue
        out[f['name']] = val
    return sense, ref, out

def parse(text, feats, verbose=False):
    # A paragraph marker can have a literal '|' as its lemma ("~\\lu |~\\wd"); protect it before splitting off the referent list.
    text = re.sub(r'(~\\lu )\|(?=~\\wd)', r'\1Paragraph', text)
    body, *refs = text.split('|')
    root = {'kind': 'root', 'children': []}
    stack = [root]
    errors = []
    for m in TOK.finditer(body):
        tag, lu = m.group(1), m.group(2).strip().rstrip('~').strip()
        k = tag[:1] if tag else ''
        if tag and k in PHRASE and lu in OPEN:
            sense, ref, fd = decode(k, tag, feats, verbose)
            node = {'kind': k, 'open': lu, 'features': fd, 'children': []}
            stack[-1]['children'].append(node); stack.append(node)
        elif not tag and lu in OPEN.values():
            top = stack[-1]
            if len(stack) == 1 or OPEN.get(top['open']) != lu:
                errors.append(f'unmatched close {lu!r}'); continue
            stack.pop()
        elif tag:
            sense, ref, fd = decode(k, tag, feats, verbose) if k in CAT else (None, None, {})
            stack[-1]['children'].append({'kind': k, 'lemma': lu, 'sense': sense, 'ref': ref, 'features': fd})
        else:
            stack[-1]['children'].append({'kind': 'punct', 'lemma': lu})
    if len(stack) != 1:
        errors.append(f'{len(stack)-1} unclosed group(s)')
    if not any(n['kind'] == 'c' for n in root['children']):
        errors.append('no clause parsed')
    referents = {str(i): r[1:] for i, r in enumerate([x for x in refs if x], 1)}
    return {'tree': root['children'], 'referents': referents, 'errors': errors}

def fmt_feats(fd):
    return ' [' + '; '.join(f'{k}={v}' for k, v in fd.items()) + ']' if fd else ''

TERSE_DROP = {'Topic NP', 'Discourse Genre', "Speaker`s Attitude", "Speaker`s Age", 'Speaker-Listener Age'}

def render_tree(nodes, depth=0, out=None, terse=False):
    out = [] if out is None else out
    pad = '  ' * depth
    for n in nodes:
        k = n['kind']
        if 'children' in n:
            fd = {a: b for a, b in n['features'].items() if not (terse and a in TERSE_DROP)}
            out.append(f"{pad}{LABEL[k]}{fmt_feats(fd)}")
            render_tree(n['children'], depth + 1, out, terse)
        elif k == 'punct':
            out.append(f"{pad}{n['lemma']}")
        else:
            s = f"{pad}{LABEL.get(k,k)} {n['lemma']}"
            if n.get('sense'): s += f" #{n['sense']}"
            if n.get('ref'): s += f" (ref {n['ref']})"
            out.append(s + fmt_feats(n['features']))
    return out

def render_flat(nodes):
    parts = []
    for n in nodes:
        if 'children' in n:
            o, c = {'{':('{','}'),'[':('[',']'),'(':('(',')')}[n['open']]
            parts.append(o + ' ' + render_flat(n['children']) + ' ' + c)
        else:
            parts.append(n['lemma'])
    return ' '.join(p for p in parts if p)

def get_verse(con, ref):
    m = re.match(r'(.+?)\s+(\d+):(\d+)$', ref)
    return con.execute("select semantic_encoding, phase_1_encoding, status from Sources where id_primary=? and id_secondary=? and id_tertiary=?", m.groups()).fetchone()

def main():
    a = sys.argv[1:]
    con = sqlite3.connect(a[0]); feats = load_features(con)
    if '--validate' in a:
        st = a[a.index('--status')+1] if '--status' in a else None
        q = "select id_primary,id_secondary,id_tertiary,semantic_encoding from Sources where trim(coalesce(semantic_encoding,''))<>''"
        if st: q += f" and status='{st}'"
        n = bad = 0; ex = []
        for b, c, v, s in con.execute(q):
            n += 1; r = parse(s, feats)
            if r['errors']: bad += 1; ex.append((f'{b} {c}:{v}', r['errors']))
        print(json.dumps({'verses': n, 'with_errors': bad, 'examples': ex[:10]}, indent=1)); return
    ref = a[1]; sem, p1, st = get_verse(con, ref)
    r = parse(sem, feats, verbose='--all-features' in a)
    if '--json' in a: print(json.dumps(r, indent=1, ensure_ascii=False))
    elif '--flat' in a: print(render_flat(r['tree']))
    else:
        hdr = f'# {ref}  [{st}]\n'
        if '--with-human' in a: hdr += f'Human Phase 1 (do NOT use when generating): {p1}\n'
        print(hdr + f'Referents: {r["referents"]}\n'); print('\n'.join(render_tree(r['tree'], terse='--terse' in a)))
        if r['errors']: print('PARSE ERRORS:', r['errors'])

if __name__ == '__main__': main()
