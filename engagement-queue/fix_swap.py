import os, re

path = os.environ['QUEUE_FILE']
doc = open(path, encoding='utf-8').read()

reply = ("Number 4 is the sleeper change. Requiring agents to self-identify at sign-in gives admins "
 "something they've never had: a real inventory of every agent touching employee Gmail, Drive and "
 "Calendar, plus a click-gate on sensitive actions. That turns agent access from an invisible API "
 "cost line into a governed identity question. And the April 1 economics mean \"we'll deal with it "
 "later\" stops working for any SaaS that reads customer mailboxes. Agree on doing the count this week.")

topic = ("Ryan Allis, 37,772 followers, founder of SaasRise &amp; Building AI Lounge (helps AI &amp; software "
 "CEOs and founders prepare for $100M+ exits) &mdash; video breakdown of Google's new rules for AI agents in "
 "Gmail, Drive, Calendar and five more apps (announced Nov 24, 2026): from Feb 1, 2027 AI agents must use "
 "Google's own MCP servers or its command tool, held to free limits of 5,000 requests a day per app per "
 "product; from April 1, 2027 paid-plan agents on the Gmail, Calendar or Drive servers get no free allowance "
 "and pay $0.10 to $0.50 per 1,000 requests; agents must self-identify at sign-in so admins can see, block or "
 "click-allow sensitive actions. Posted ~2:37 AM PKT (minutes ago).")

card = f'''
<div class="item" data-id="li-7534370056772812802" data-batch="Batch 24" data-batch-label="Batch 24 &mdash; Fri, Dec 4, 2026" data-platform="LinkedIn">
  <div class="topic"><span class="chip chip-linkedin">LinkedIn</span>{topic}</div>
  <div class="reply" id="r-li-7534370056772812802">{reply}</div>
  <div class="actions">
    <button class="btn copy" data-target="r-li-7534370056772812802">Copy</button>
    <button class="btn mark" data-id="li-7534370056772812802">Mark</button>
    <a class="btn open" href="https://www.linkedin.com/posts/ryanallis_google-just-changed-the-rules-for-ai-agents-ugcPost-7534370056772812802-FLM4/" target="_blank" rel="noopener">Open Post</a>
    <button class="btn done" data-id="li-7534370056772812802">Completed</button>
    <button class="btn undo" data-id="li-7534370056772812802">Undo</button>
  </div>
</div>
'''

def card_span(doc, cid):
    m = re.search(r'<div class="item" data-id="' + cid + '"', doc)
    assert m, cid
    i = m.start()
    depth = 1; k = i
    while depth > 0:
        o = doc.find('<div', k+1); c = doc.find('</div>', k+1)
        if o != -1 and o < c: depth += 1; k = o
        else:
            assert c != -1
            depth -= 1; k = c
    return i, k + len('</div>')

if 'li-7534370056772812802' in doc and 'li-7534364418827206656' not in doc:
    print('already swapped')
    raise SystemExit(0)

assert 'li-7534364418827206656' in doc and 'li-7534370056772812802' not in doc
assert '</html>' in doc, 'page looks broken; refusing to edit'

i, end = card_span(doc, 'li-7534364418827206656')
removed = doc[i:end]
assert removed.count('data-id="li-7534364418827206656"') == 4
assert 'Undo' in removed and 'Completed' in removed
while end < len(doc) and doc[end] in ' \n': end += 1

new = doc[:i] + card.strip() + "\n\n" + doc[end:]
ids = re.findall(r'data-id="((?:x-|li-)\d+)"', new)
assert 'li-7534364418827206656' not in ids
assert ids.count('li-7534370056772812802') == 4
assert 'wajo-eng-queue-done-v1' in new and 'wajo-eng-queue-mark-v1' in new
open(path, 'w', encoding='utf-8').write(new)
print('swapped: congedo out, ryan allis in; occurrences', len(ids))
