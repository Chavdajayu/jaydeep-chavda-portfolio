# -*- coding: utf-8 -*-
"""Build the Jaydeep portfolio clone from the captured reference pages.

Reads the live-captured pages in .tmp/live, replaces content and writes the
final static pages to en/. The reference runtime (Next.js CSS + JS chunks) is
kept so the layout, styling and animations stay identical.
"""
import os, re, html, shutil, sys, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import clone_content as C
import clone_pages as PG
import clone_services as SV

REF = '.tmp/live'

OUT = {
    'home': 'en/index.html',
    'work_': 'en/work/index.html',
    'work_bloodlink_': 'en/work/visitsafe/index.html',
    'work_lumio-ai_': 'en/work/ssems/index.html',
    'work_foliofa_': 'en/work/actionverse/index.html',
    'work_weblix_': 'en/work/medi-payment-reminder/index.html',
    'services_': 'en/services/index.html',
    'services_idea-strategy_': 'en/services/project-planning/index.html',
    'services_ux_': 'en/services/ui-ux-design/index.html',
    'services_ui-brand_': 'en/services/frontend-development/index.html',
    'services_development_': 'en/services/full-stack-development/index.html',
    'services_seo_': 'en/services/wordpress-shopify/index.html',
    'services_security-speed_': 'en/services/testing-qa/index.html',
    'services_launch_': 'en/services/data-automation/index.html',
    'services_marketing-strategy_': 'en/services/deployment-care/index.html',
    'about_': 'en/about/index.html',
    'contact_': 'en/contact/index.html',
    'insights_': 'en/insights/index.html',
    'insights_plan-your-mvp_': 'en/insights/plan-your-mvp/index.html',
    'insights_website-that-brings-customers_': 'en/insights/website-that-brings-customers/index.html',
    'privacy_': 'en/privacy/index.html',
    'terms_': 'en/terms/index.html',
}

TAG_HOME = [
    ('Research', 'Scope'), ('Roadmap', 'Timeline'), ('MVP', 'Testing'),
    ('User flows', 'UI design'), ('Wireframes', 'Responsive design'), ('Prototype', 'Figma'),
    ('UI design', 'React'), ('Brand identity', 'JavaScript'), ('Design system', 'Tailwind CSS'),
    ('Frontend', 'React'), ('Backend', 'Flask'), ('APIs', 'Node.js'), ('CMS', 'Firebase'), ('AI chatbot included', 'MySQL'),
    ('Keywords', 'WordPress'), ('Content', 'Shopify'), ('Backlinks', 'Content updates'), ('Speed', 'Link checks'),
    ('SSL', 'Manual testing'), ('Backups', 'UI testing'), ('Performance', 'Bug reports'),
    ('Hosting', 'Python'), ('Updates', 'SQL'), ('Support', 'Automation'),
    ('Optional', 'Vercel'), ('Strategy calls', 'Domain setup'),
]
TAG_SERVICES = [
    ('Discovery call', 'Discovery'), ('Research', 'Scope'), ('MVP features', 'Milestones'),
    ('User journeys', 'UI design'), ('Information architecture', 'Wireframes'), ('Wireframes', 'Responsive design'),
    ('Visual identity', 'React'), ('Web & mobile screens', 'JavaScript'), ('Design system', 'Tailwind CSS'),
    ('Frontend', 'React'), ('Backend & APIs', 'Flask & APIs'), ('Integrations', 'Node.js'), ('AI chatbot included', 'Firebase'),
    ('Technical SEO', 'Pages'), ('Keywords & on-page', 'Content updates'), ('Analytics', 'Link checks'),
    ('Speed', 'Performance'), ('SSL & security headers', 'Manual testing'), ('Backups & protection', 'Bug reports'),
    ('Go-live', 'Deployment'), ('Final checks', 'Live checks'), ('Training', 'Handover'),
    ('Customer & message', 'Verification'), ('Channels', 'Records'), ('Launch plan', 'Next steps'),
]


def rsc_esc(x):
    """Escape text the way the Next.js RSC payload stores it."""
    return (x.replace('&', '\\u0026').replace('<', '\\u003c').replace('>', '\\u003e')
             .replace("'", "\\'").replace('"', '\\"'))


_care = [('Hosting', 'Deployment'), ('Maintenance', 'QA'), ('Updates', 'Fixes'),
         ('Security', 'Testing'), ('Support', 'Updates')]
CARE_CHIPS = []
for _o, _n in _care:
    CARE_CHIPS.append((f'text-ink-soft ">{_o}</span>', f'text-ink-soft ">{_n}</span>'))
    CARE_CHIPS.append((f'"children":"{_o}"', f'"children":"{_n}"'))
    CARE_CHIPS.append((f'"span","{_o}",', f'"span","{_n}",'))

_what = [('Mobile apps', 'Web apps'), ('SaaS', 'Full-stack'),
         ('Dashboards', 'WordPress / Shopify'), ('E-commerce', 'QA & testing')]
WHAT_BUILD = []
for _o, _n in _what:
    WHAT_BUILD.append((f'>{_o}<', f'>{_n}<'))
    WHAT_BUILD.append((f'"{_o}"', f'"{_n}"'))

AI_TAG = [
    ('<span class="svc-tag svc-tag-lime">AI chatbot included</span>',
     '<span class="svc-tag svc-tag-lime">MySQL</span>'),
    ('"highlight":"AI chatbot included"', '"highlight":"MySQL"'),
]

PAGE_EXTRA = {
    'home': CARE_CHIPS + WHAT_BUILD + AI_TAG,
    'services_': CARE_CHIPS + AI_TAG,
}

CLEANUP = [
    ("hello@jaydeep.antideploy.app", "chavdajaydeep128@gmail.com"),
    ("+212658447588", "+917046535767"),
    ("[Year]", "2026"),
    ("Casablanca", "Ahmedabad"),
    ("Hosting · Setting up", "Deployment · Setting up"),
    ("Updates · Pending", "Fixes · Pending"),
    ("Security scan · Running", "Testing · Running"),
    ("Hosting · Live", "Deployment · Live"),
    ("+212 6 12 34 56 78", "+91 98765 43210"),
]

JSONLD_SERVICE_NAMES = [
    ("Idea & Strategy", "Project Planning & Strategy"),
    ("Security & Speed", "Website Testing & QA"),
    ("Launch & Care", "Data & Automation"),
    ("Marketing Strategy", "Deployment & Care"),
    ("UI & Brand", "Frontend Development"),
    ("UX", "UI/UX & Responsive Design"),
    ("SEO", "WordPress & Shopify"),
    ("Development", "Full-Stack Web Apps"),
]


def fix_jsonld(doc):
    # JSON-LD lives in the server-rendered DOM only; the RSC copy of the
    # service data is rendered as card titles and must stay in sync with
    # the visible DOM, so only patch the DOM slice.
    cut = doc.find('self.__next_f')
    if cut < 0:
        return doc
    dom, rsc = doc[:cut], doc[cut:]
    pairs = [('"name":"' + old + '"', '"name":"' + new + '"')
             for old, new in JSONLD_SERVICE_NAMES]
    return apply_pairs(dom, pairs) + rsc


def esc(s):
    return (s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
             .replace('"', '&quot;').replace("'", '&#x27;'))


def apply_pairs(doc, pairs):
    for item in pairs:
        if len(item) == 3:
            old, new, limit = item
        else:
            old, new = item
            limit = -1
        variants = [(old, new)]
        eo, en = esc(old), esc(new)
        if eo != old:
            variants.append((eo, en))
        ro, rn = rsc_esc(old), rsc_esc(new)
        if ro != old:
            variants.append((ro, rn))
        for o, n in variants:
            if not o or o == n:
                continue
            doc = doc.replace(o, n, limit) if limit >= 0 else doc.replace(o, n)
    return doc


def txt(x):
    x = re.sub(r'<[^>]+>', '', x)
    return html.unescape(x).strip()


def service_pairs(key, doc, p):
    """Build replacements from the reference service page's own content."""
    dom = doc[:doc.find('self.__next_f')] if 'self.__next_f' in doc else doc
    pairs = []

    def add(old, new):
        old, new = old.strip(), new.strip()
        if old and old != new:
            pairs.append((old, new))

    m = re.search(r'<h1 id="page-title"[^>]*>(.*?)</h1>', dom, re.S)
    if m:
        add(txt(m.group(1)), p['title'])
    m = re.search(r'<p class="m-0 max-w-\[52ch\][^>]*><span class="font-semibold text-ink">(.*?)<!-- -->\.</span> <!-- -->(.*?)</p>', dom, re.S)
    if m:
        add(txt(m.group(1)), p['sub'])
        add(txt(m.group(2)), p['desc'])

    sec = dom[dom.find('id="problem"'):]
    sec = sec[:sec.find('</section>')]
    m = re.search(r'<p class="m-0 max-w-\[60ch\][^>]*>(.*?)</p>', sec, re.S)
    if m:
        add(txt(m.group(1)), p['problem'])

    sec = dom[dom.find('id="what"'):]
    sec = sec[:sec.find('</section>')]
    olds = re.findall(r'<h3[^>]*>(.*?)</h3><p[^>]*>(.*?)</p>', sec, re.S)
    if len(olds) != len(p['what']):
        print(f'  ! {key}: what count {len(olds)} vs {len(p["what"])}')
    for (ot, od), (nt, nd) in zip(olds, p['what']):
        add(txt(ot), nt)
        add(txt(od), nd)
    if len(olds) > len(p['what']):
        for ot, od in olds[len(p['what']):]:
            add(txt(ot), 'Details'); add(txt(od), 'Agreed in the scope.')

    sec = dom[dom.find('id="deliverables"'):]
    sec = sec[:sec.find('</section>')]
    olds = re.findall(r'<li class="flex items-start gap-3[^"]*">.*?</span>(.*?)</li>', sec, re.S)
    if len(olds) != len(p['deliverables']):
        print(f'  ! {key}: deliverables count {len(olds)} vs {len(p["deliverables"])}')
    for ot, nt in zip(olds, p['deliverables']):
        add(txt(ot), nt)
    if len(olds) > len(p['deliverables']):
        for ot in olds[len(p['deliverables']):]:
            add(txt(ot), 'Documentation')
    m = re.search(r'Tools we use</p><ul[^>]*>(.*?)</ul>', sec, re.S)
    if m:
        tools = [txt(x) for x in re.findall(r'<span class="svc-tag">(.*?)</span>', m.group(1))]
        if len(tools) != len(p['tools']):
            print(f'  ! {key}: tools count {len(tools)} vs {len(p["tools"])}')
        for ot, nt in zip(tools, p['tools']):
            add(ot, nt)
        if len(tools) > len(p['tools']):
            # extra chips: replace with a harmless related tool
            extra = ['Git', 'GitHub', 'Figma', 'Vercel']
            for i, ot in enumerate(tools[len(p['tools']):]):
                add(ot, extra[i % len(extra)])
    m = re.search(r'<p class="m-0 text-2xl font-medium">(.*?)</p>', sec, re.S)
    if m:
        add(txt(m.group(1)), p['duration'])

    sec = dom[dom.find('id="faq"'):]
    sec = sec[:sec.find('</section>')]
    answers = [txt(x) for x in re.findall(r'<p class="fq-answer">(.*?)</p>', sec, re.S)]
    questions = [txt(x) for x in re.findall(r'<span class="fq-q">(.*?)</span>', sec, re.S)]
    for oa, (nq, na) in zip(answers, p['faq']):
        add(oa, na)
    for oq, (nq, na) in zip(questions, p['faq']):
        add(oq, nq)
    return pairs


def tag_pairs(tags):
    """Replace service tag chips in both the DOM and the RSC `tags` arrays."""
    pairs = []
    for old, new in tags:
        # plain replacements (DOM span; RSC quoted string handled below)
        pairs.append((f'<span class="svc-tag">{old}</span>', f'<span class="svc-tag">{new}</span>'))
    return pairs


def apply_tag_pairs(doc, tags):
    for old, new in tags:
        pairs = [(f'<span class="svc-tag">{old}</span>', f'<span class="svc-tag">{new}</span>')]
        eo, en = esc(old), esc(new)
        if eo != old:
            pairs.append((f'<span class="svc-tag">{eo}</span>', f'<span class="svc-tag">{en}</span>'))
        doc = apply_pairs(doc, pairs)

    # RSC: only inside "tags":[...] arrays
    def fix(m):
        inner = m.group(0)
        for old, new in tags:
            for o, n in ((old, new), (rsc_esc(old), rsc_esc(new))):
                inner = inner.replace(f'"{o}"', f'"{n}"')
        return inner

    return re.sub(r'"tags":\[[^\]]*\]', fix, doc)


HEAD_SNIPPET = '<script>(function(){document.addEventListener("click",function(e){try{if(e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;var a=e.target&&e.target.closest?e.target.closest("a[href]"):null;if(!a)return;var h=a.getAttribute("href");if(!h||h.charAt(0)==="#"||a.target==="_blank")return;if(/^(mailto:|tel:|javascript:)/i.test(h))return;var u=new URL(a.href,location.href);if(u.origin!==location.origin)return;if(u.pathname===location.pathname&&u.search===location.search&&u.hash)return;e.preventDefault();e.stopPropagation();location.href=u.pathname+u.search+u.hash;}catch(err){}},true);})();</script>'
EXTRA_HEAD = '<link rel="stylesheet" href="/assets/clone.css"/><script src="/assets/clone.js" defer></script>'


def inject(doc):
    if '</head>' in doc:
        # navigation script first (before React), clone css/js
        doc = doc.replace('<head>', '<head>' + HEAD_SNIPPET, 1)
        doc = doc.replace('</head>', EXTRA_HEAD + '</head>', 1)
    return doc


PUSH_OPEN = '<script>self.__next_f.push([1,'
PUSH_CLOSE = '])</script>'


def split_rsc(doc):
    """Split the HTML into the server-rendered DOM and the Next RSC scripts."""
    marker = 'self.__next_f=self.__next_f||[]'
    i = doc.find(marker)
    if i < 0:
        return doc, None
    cut = doc.rfind('<script>', 0, i)
    return doc[:cut], doc[cut:]


def decode_rsc(rsc):
    parts, pieces, pos = [], [], 0
    while True:
        i = rsc.find(PUSH_OPEN, pos)
        if i < 0:
            break
        j = rsc.find(PUSH_CLOSE, i + len(PUSH_OPEN))
        if j < 0:
            break
        pieces.append(rsc[pos:i])
        parts.append(json.loads(rsc[i + len(PUSH_OPEN):j]))
        pos = j + len(PUSH_CLOSE)
    pieces.append(rsc[pos:])
    return ''.join(parts), pieces


def encode_rsc(stream, pieces):
    js = json.dumps(stream, ensure_ascii=False)
    js = js.replace('<', '\u003c').replace(' ', '\u2028').replace(' ', '\u2029')
    script = PUSH_OPEN + js + PUSH_CLOSE
    return pieces[0] + script + pieces[-1]


HEX = '0123456789abcdef'


def parse_flight(stream):
    """Parse Flight rows; text rows (id:T<len>,<text>) keep their text separate."""
    rows, p, n = [], 0, len(stream)
    while p < n:
        q = p
        while q < n and stream[q] in HEX:
            q += 1
        if q > p and q < n and stream[q] == ':' and q + 1 < n and stream[q + 1] == 'T':
            r = q + 2
            while r < n and stream[r] in HEX:
                r += 1
            if r < n and stream[r] == ',':
                size = int(stream[q + 2:r], 16)
                cs = r + 1
                if cs + size <= n:
                    rows.append(('T', stream[p:q + 2], stream[cs:cs + size]))
                    p = cs + size
                    continue
        nl = stream.find(chr(10), p)
        if nl < 0:
            rows.append(('raw', stream[p:], None))
            break
        rows.append(('raw', stream[p:nl + 1], None))
        p = nl + 1
    return rows


def apply_rows(rows, fn):
    out = []
    for kind, head, content in rows:
        if kind == 'T':
            c = fn(content)
            out.append(head + format(len(c), 'x') + ',' + c)
        else:
            out.append(fn(head))
    return ''.join(out)


def apply_tags(doc, tags):
    return apply_tag_pairs(doc, tags)


def run_pipeline(text, plan):
    for pairs in plan['groups']:
        text = apply_pairs(text, pairs)
    if plan.get('tags'):
        text = apply_tags(text, plan['tags'])
    for pairs in plan['after_tags']:
        text = apply_pairs(text, pairs)
    return text


def main():
    total = 0
    for key, out in OUT.items():
        src = os.path.join(REF, key + '.html')
        if not os.path.exists(src):
            print('MISSING SOURCE', src)
            continue
        raw = open(src, encoding='utf-8').read()

        groups = []
        after_tags = []
        if key in PG.PAGES:
            groups.append(PG.PAGES[key])
        if key in SV.SERVICE_PAGES:
            p = SV.SERVICE_PAGES[key]
            sp = service_pairs(key, raw, p)
            if key == 'services_marketing-strategy_':
                sp = sp + [('>Optional add-on<', '>Service<'),
                           ('"Optional add-on"', '"Service"')]
            title_fix = {
                'services_ux_': [('UI/UX & Responsive Design Design', 'UI/UX & Responsive Design')],
                'services_ui-brand_': [('UI Design & Brand', 'Frontend Development')],
                'services_development_': [('Web & App Full-Stack Web Apps', 'Full-Stack Web Apps')],
            }
            sp = sp + title_fix.get(key, [])
            groups.append(sp)
        if key in C.PAGES:
            groups.append(C.PAGES[key])
            if key == 'services_':
                groups.append(C._home_svc_pairs + [('Go-to-market plan', 'Vercel · Render · Domains · Fixes')])
        if key in PAGE_EXTRA:
            after_tags.append(PAGE_EXTRA[key])
        after_tags.append(C.GLOBAL)
        after_tags.append(CLEANUP)

        plan = {
            'groups': groups,
            'tags': TAG_HOME if key == 'home' else (TAG_SERVICES if key == 'services_' else None),
            'after_tags': after_tags,
        }

        dom, rsc = split_rsc(raw)
        dom = run_pipeline(dom, plan)
        if key in ('home', 'services_'):
            dom = fix_jsonld(dom)
        if rsc is not None:
            stream, pieces = decode_rsc(rsc)
            rows = parse_flight(stream)
            stream = apply_rows(rows, lambda t: run_pipeline(t, plan))
            rsc = encode_rsc(stream, pieces)
            doc = dom + rsc
        else:
            doc = dom
        doc = inject(doc)

        dst = os.path.join(ROOT, out)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'w', encoding='utf-8', newline='\n').write(doc)
        total += 1
        print(f'{key:42s} -> {out}')
    print('pages written:', total)

    # Patch the one JS chunk with a hard-coded brand string.
    chunk = os.path.join(ROOT, '_next/static/chunks/app/[locale]/insights/page-bc0dea5a26bf23b2.js')
    if os.path.exists(chunk):
        s = open(chunk, encoding='utf-8').read()
        s2 = s.replace('Atlas \xb7 Insights', 'Jaydeep \xb7 Insights')
        if s != s2:
            open(chunk, 'w', encoding='utf-8').write(s2)
            print('patched insights chunk')


if __name__ == '__main__':
    main()
