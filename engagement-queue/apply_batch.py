import json, glob, os, re

path = os.environ['QUEUE_FILE']
html = open(path, encoding='utf-8').read()
existing = set(re.findall(r'data-id="((?:x|li)-\d+)"', html))
marker = '</div>\n<script>'
idx = html.rfind(marker)
if idx == -1:
    raise SystemExit('store close marker not found; refusing to edit')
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
            # same id re-sent: replace that card block in place (content update)
            pat = re.compile('<div class="item" data-id="' + re.escape(cid) + '".*?\n</div>\n', re.S)
            if pat.search(html):
                html = pat.sub(lambda _m: card, html, count=1)
                replaced += 1
            continue
        existing.add(cid)
        blocks.append(card)
        added += 1
    if blocks:
        html = html[:idx] + '\n\n' + '\n\n'.join(blocks) + '\n\n' + html[idx:]
    os.remove(f)
open(path, 'w', encoding='utf-8').write(html)
print('added', added, 'replaced', replaced, 'cards in', path)
