import json, glob, os, re

path = os.environ['QUEUE_FILE']
base = os.path.dirname(path) or '.'
html = open(path, encoding='utf-8', newline='').read()

token = re.compile(r'<div\b|</div>')

def script_spans(h):
    out = []
    for m in re.finditer(r'<script\b', h):
        e = h.find('</script>', m.end())
        out.append((m.start(), len(h) if e == -1 else e + 9))
    return out

def bad_span(s):
    return (s[1] - s[0]) > 3000 or '<script' in html[s[0]:s[1]]

def find_block(h, cid, spans):
    start = 0
    while True:
        i = h.find('<div class="item" data-id="' + cid + '"', start)
        if i == -1:
            return None
        if not any(s <= i < e for s, e in spans):
            depth = 0
            for m in token.finditer(h, i):
                if m.group(0).startswith('<div'):
                    depth += 1
                else:
                    depth -= 1
                    if depth == 0:
                        span = (i, m.end())
                        return None if bad_span(span) else span
            return None
        start = i + 1

def safe_marker_pos(h):
    for m in reversed(list(re.finditer(re.escape('</div>\n<script>'), h))):
        i = m.start()
        pre = h[:i]
        if pre.count('<script') == pre.count('</script>'):
            return i
    raise SystemExit('no safe store-close marker found; refusing to edit')

spans = script_spans(html)
existing = set(m.group(1) for m in re.finditer(r'data-id="((?:x|li)-\d+)"', html)
               if not any(s <= m.start() < e for s, e in spans))

added = replaced = 0
for f in sorted(glob.glob(os.path.join(base, 'batch-*.json'))):
    data = json.load(open(f, encoding='utf-8'))
    blocks = []
    for card in data.get('cards_html', []):
        m = re.search(r'data-id="((?:x|li)-\d+)"', card)
        if not m:
            continue
        cid = m.group(1)
        if cid in existing:
            span = find_block(html, cid, spans)
            if span:
                html = html[:span[0]] + card.rstrip() + html[span[1]:]
                replaced += 1
            continue
        if '<div class="item"' not in card:
            continue
        existing.add(cid)
        blocks.append(card.rstrip())
        added += 1
    if blocks:
        idx = safe_marker_pos(html)
        html = html[:idx] + '\n\n' + '\n\n'.join(blocks) + '\n\n' + html[idx:]
        spans = script_spans(html)
    os.remove(f)

# dedup pass: drop later duplicate card blocks outside scripts only
spans = script_spans(html)
blocks = []
i = 0
while True:
    i = html.find('<div class="item" data-id="', i)
    if i == -1:
        break
    if any(s <= i < e for s, e in spans):
        i += 27
        continue
    m = re.match(r'<div class="item" data-id="((?:x|li)-\d+)"', html[i:])
    if not m:
        i += 27
        continue
    depth = 0
    end = None
    for t in token.finditer(html, i):
        if t.group(0).startswith('<div'):
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                end = t.end()
                break
    if end is None or bad_span((i, end)):
        i += 27
        continue
    blocks.append((i, end, m.group(1)))
    i = end

keepers = {}
for pos, end, cid in blocks:
    keepers.setdefault(cid, (pos, end))
keep_pos = set(v[0] for v in keepers.values())
dups = 0
for pos, end, cid in blocks:
    if pos in keep_pos:
        continue
    w = end
    while w < len(html) and html[w] in '\n \t':
        w += 1
    if w == end:
        html = html[:pos] + '\n\n' + html[end:]
    else:
        html = html[:pos] + html[w:]
    dups += 1

open(path, 'w', encoding='utf-8', newline='').write(html)
print('added', added, 'replaced', replaced, 'dups removed', dups, 'cards in', path)
