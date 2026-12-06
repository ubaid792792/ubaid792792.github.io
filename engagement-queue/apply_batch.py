import json, glob, os, re

path = os.environ['QUEUE_FILE']
html = open(path, encoding='utf-8').read()
existing = set(re.findall(r'data-id="((?:x|li)-\d+)"', html))
marker = '</div>\n<script>'
idx = html.rfind(marker)
if idx == -1:
    raise SystemExit('store close marker not found; refusing to edit')
token = re.compile(r'<div\b|</div>')

def find_block(h, cid):
    i = h.find('<div class="item" data-id="' + cid + '"')
    if i == -1:
        return None
    depth = 0
    for m in token.finditer(h, i):
        if m.group(0).startswith('<div'):
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                return (i, m.end())
    return None

added = replaced = 0
for f in sorted(glob.glob(os.path.join(os.path.dirname(path) or '.', 'batch-*.json'))):
    data = json.load(open(f, encoding='utf-8'))
    blocks = []
    for card in data.get('cards_html', []):
        m = re.search(r'data-id="((?:x|li)-\d+)"', card)
        if not m:
            continue
        cid = m.group(1)
        if cid in existing:
            span = find_block(html, cid)
            if span:
                html = html[:span[0]] + card.rstrip() + html[span[1]:]
                replaced += 1
            continue
        existing.add(cid)
        blocks.append(card.rstrip())
        added += 1
    if blocks:
        html = html[:idx] + '\n\n' + '\n\n'.join(blocks) + '\n\n' + html[idx:]
        idx = html.rfind(marker)
    os.remove(f)
open(path, 'w', encoding='utf-8').write(html)
print('added', added, 'replaced', replaced, 'cards in', path)
