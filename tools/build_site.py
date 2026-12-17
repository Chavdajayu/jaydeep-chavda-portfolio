# -*- coding: utf-8 -*-
"""Build Jaydeepsinh Chavda's portfolio HTML pages from content.py."""
import html
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import content as C

OUT = os.path.join(ROOT, "en")
SITE = C.SITE.rstrip("/")


def esc(s):
    return html.escape(str(s), quote=True)


def tag_list(items, cls="tags"):
    return '<ul class="%s">%s</ul>' % (cls, "".join("<li>%s</li>" % esc(x) for x in items))


def bullets(items):
    return '<ul class="bullets">%s</ul>' % "".join("<li>%s</li>" % esc(x) for x in items)


def page(title, body, current, description="", canonical_path="/"):
    nav_items = [
        ("Home", "/en/"),
        ("Work", "/en/work/"),
        ("Services", "/en/services/"),
        ("About", "/en/about/"),
        ("Insights", "/en/insights/"),
        ("Contact", "/en/contact/"),
    ]
    nav_links = "".join(
        '<a href="%s"%s>%s</a>' % (href, ' aria-current="page"' if href == current else "", esc(label))
        for label, href in nav_items
    )
    mobile_links = "".join(
        '<a href="%s"%s>%s <span>%02d</span></a>' % (href, ' aria-current="page"' if href == current else "", esc(label), i + 1)
        for i, (label, href) in enumerate(nav_items)
    )
    head = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<link rel="canonical" href="%s%s">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:image" content="%s/assets/og-image.jpg">
<meta property="og:url" content="%s%s">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/assets/css/site.css">
<script defer src="/assets/js/site.js"></script>
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
""" % (esc(title), esc(description), SITE, canonical_path, esc(title), esc(description), SITE, SITE, canonical_path)
    header = """
<header class="site-header" data-header>
  <div class="nav-shell">
    <a class="brand" href="/en/">
      <span class="brand-mark">JC</span>
      <span class="brand-name">%s</span>
    </a>
    <nav class="nav-links" aria-label="Primary">%s</nav>
    <a class="nav-cta" href="/en/contact/">Let's talk <span class="dot">&rarr;</span></a>
    <button class="nav-toggle" data-menu-toggle aria-expanded="false" aria-label="Menu">
      <span class="nav-toggle-bars"><span></span><span></span></span>
      Menu
    </button>
  </div>
</header>
<div class="mobile-menu" data-mobile-menu hidden>
  <nav>%s</nav>
  <div class="mobile-menu-foot">
    <p>%s &middot; %s</p>
    <a href="mailto:%s">%s</a>
    <a href="%s" target="_blank" rel="noopener">WhatsApp</a>
    <a class="btn btn-primary" href="/en/contact/">Start a project</a>
  </div>
</div>
<main id="main">
""" % (esc(C.NAME), nav_links, mobile_links, esc(C.NAME), esc(C.ROLE), esc(C.EMAIL), esc(C.EMAIL), C.WHATSAPP)
    footer = """
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-top">
      <div class="footer-brand">
        <a class="brand" href="/en/">
          <span class="brand-mark">JC</span>
          <span class="brand-name">%s</span>
        </a>
        <p>%s</p>
        <span class="footer-avail">Available for freelance &amp; full-time</span>
      </div>
      <div class="footer-col">
        <h3>Pages</h3>
        <ul>
          <li><a href="/en/">Home</a></li>
          <li><a href="/en/work/">Work</a></li>
          <li><a href="/en/services/">Services</a></li>
          <li><a href="/en/about/">About</a></li>
          <li><a href="/en/insights/">Insights</a></li>
          <li><a href="/en/contact/">Contact</a></li>
        </ul>
      </div>
      <div class="footer-col">
        <h3>Projects</h3>
        <ul>
%s
        </ul>
      </div>
      <div class="footer-col">
        <h3>Contact</h3>
        <ul>
          <li><a href="mailto:%s">%s</a></li>
          <li><a href="tel:%s">%s</a></li>
          <li><a href="%s" target="_blank" rel="noopener">WhatsApp</a></li>
          <li><a href="%s" target="_blank" rel="noopener">LinkedIn</a></li>
        </ul>
      </div>
    </div>
    <div class="footer-word" aria-hidden="true">Jaydeep</div>
    <div class="footer-bottom">
      <span>&copy; <span data-year></span> %s. All rights reserved.</span>
      <div class="footer-legal">
        <a href="/en/privacy/">Privacy</a>
        <a href="/en/terms/">Terms</a>
        <a href="%s" target="_blank" rel="noopener">Resume PDF</a>
      </div>
    </div>
  </div>
</footer>
<div class="chat-widget" data-chat>
  <div class="chat-panel" data-chat-panel hidden>
    <div class="chat-head">
      <span class="avatar">JC</span>
      <div>
        <strong>%s</strong>
        <span>Frontend Developer &middot; replies within a day</span>
      </div>
      <button class="chat-close" data-chat-close aria-label="Close chat">&times;</button>
    </div>
    <div class="chat-log" data-chat-log>
      <p class="chat-msg bot">Hi! Ask me about my work, stack, availability, or how to get in touch.</p>
    </div>
    <div class="chat-chips">
      <button class="chat-chip" data-chat-reply="work">My work</button>
      <button class="chat-chip" data-chat-reply="stack">Tech stack</button>
      <button class="chat-chip" data-chat-reply="services">Services</button>
      <button class="chat-chip" data-chat-reply="availability">Availability</button>
      <button class="chat-chip" data-chat-reply="contact">Contact</button>
    </div>
    <form class="chat-form" data-chat-form>
      <input type="text" placeholder="Type a question&hellip;" aria-label="Message">
      <button type="submit" aria-label="Send">&rarr;</button>
    </form>
  </div>
  <button class="chat-launch" data-chat-toggle aria-expanded="false" aria-label="Open chat">
    <svg class="chat-ic" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
    <svg class="close-ic" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
  </button>
</div>
</body>
</html>
""" % (
        esc(C.NAME),
        "Frontend developer building responsive websites and web apps. Based in Ahmedabad, India.",
        "".join("<li><a href=\"/en/work/%s/\">%s</a></li>" % (p["slug"], esc(p["title"])) for p in C.PROJECTS),
        esc(C.EMAIL), esc(C.EMAIL), C.PHONE_TEL, esc(C.PHONE_DISPLAY), C.WHATSAPP, C.LINKEDIN,
        esc(C.NAME), C.RESUME, esc(C.NAME),
    )
    return head + header + body + footer


def write_page(relpath, content):
    full = os.path.join(OUT, relpath)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", relpath)


# ---------- Home ----------
def home_body():
    projects_html = "".join(
        """<article class="work-card reveal" data-work-item data-category="%s">
  <a class="work-shot" href="/en/work/%s/"><img src="%s" alt="%s" loading="lazy"><span class="work-badge">%s</span></a>
  <div class="work-body">
    <span class="work-kicker">%s</span>
    <h3><a href="/en/work/%s/">%s</a></h3>
    <p>%s</p>
    %s
    <div class="work-foot">
      <span>%s</span>
      <span class="spacer"></span>
      <a class="link-arrow" href="/en/work/%s/">Read case study &rarr;</a>
    </div>
  </div>
</article>"""
        % (
            esc(p["category"]), p["slug"], esc(p["image"]), esc(p["image_alt"]), esc(p["badge"]),
            esc(p["kicker"]), p["slug"], esc(p["title"]), esc(p["short"]), tag_list(p["tags"]),
            esc(p.get("timeline", "")), p["slug"],
        )
        for p in C.PROJECTS
    )
    services_html = "".join(
        """<a class="service-card reveal" href="/en/services/%s/">
  <div class="service-card-top">
    <span class="num">%s</span>
    <span class="arrow-chip">&rarr;</span>
  </div>
  <h3>%s</h3>
  <p>%s</p>
  %s
</a>"""
        % (s["slug"], esc(s["num"]), esc(s["title"]), esc(s["short"]), tag_list(s["tags"]))
        for s in C.SERVICES
    )
    marquee_items = "".join('<span class="marquee-item">%s</span>' % esc(x) for x in C.TECH_MARQUEE)
    marquee = '<div class="marquee"><div class="marquee-track">%s%s</div></div>' % (marquee_items, marquee_items)
    stats = """
<div class="stats">
  <div class="stat reveal"><strong>5</strong><span>Live projects shipped</span></div>
  <div class="stat reveal"><strong>8</strong><span>Services offered</span></div>
  <div class="stat reveal"><strong>3</strong><span>Roles so far</span></div>
  <div class="stat reveal"><strong>4</strong><span>Certifications</span></div>
</div>
"""
    values = "".join(
        """<article class="value-card reveal">
  <span class="value-ic">%s</span>
  <h3>%s</h3>
  <p>%s</p>
</article>"""
        % (ic, esc(t), esc(d))
        for ic, t, d in [
            ("01", "Clear communication", "I keep scope, progress, and next steps visible. You always know what is being built and why."),
            ("02", "Responsive by default", "Every page is designed and tested for phones, tablets, and desktops before handover."),
            ("03", "Content accuracy", "I check text, links, and redirects against source documents before a page goes live."),
            ("04", "Practical solutions", "I choose tools that fit the project and the team, not the other way around."),
        ]
    )
    return """
<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy reveal">
      <span class="eyebrow">Frontend Developer &middot; Ahmedabad, India</span>
      <h1>Building clean, useful web products that people can actually use.</h1>
      <p class="lede">I am %s, a frontend developer at TechForbs Services. I build responsive websites and web apps with React, JavaScript, Python, Flask, Node.js, and Firebase, and I care about the details that make a page feel finished.</p>
      <div class="hero-actions">
        <a class="btn btn-dark" href="/en/work/">See my work &rarr;</a>
        <a class="btn btn-ghost" href="/en/contact/">Get in touch</a>
      </div>
      <div class="hero-meta">
        <a href="mailto:%s">%s</a>
        <span>%s</span>
        <a href="%s" target="_blank" rel="noopener">LinkedIn &rarr;</a>
      </div>
    </div>
    <div class="hero-visual reveal">
      <div class="hero-deco" aria-hidden="true"></div>
      <figure class="hero-photo">
        <img src="/assets/img/jaydeep.jpg" alt="Portrait of %s" width="430" height="538">
        <figcaption class="hero-photo-plate">
          <span>%s</span>
          <span>Frontend Developer</span>
        </figcaption>
      </figure>
      <div class="hero-badge one"><span class="pulse"></span><div>Open to freelance<br><small>and full-time roles</small></div></div>
      <div class="hero-badge two"><span class="pulse"></span><div>Based in<br><small>Ahmedabad, India</small></div></div>
    </div>
  </div>
</section>
%s
<section class="section">
  <div class="wrap">
    <div class="sec-head reveal">
      <div>
        <span class="eyebrow">Selected work</span>
        <h2 class="sec-title">Projects I have shipped.</h2>
      </div>
      <div class="sec-head-side">
        <p>Five projects across web apps, platforms, booking, and portfolio work. Each one taught me something new.</p>
        <a class="link-arrow" href="/en/work/">All projects &rarr;</a>
      </div>
    </div>
    <div class="work-grid">%s</div>
  </div>
</section>
<section class="services-dark section">
  <div class="wrap">
    <div class="sec-head reveal">
      <div>
        <span class="eyebrow on-dark">Services</span>
        <h2 class="sec-title on-dark">What I can help with.</h2>
      </div>
      <div class="sec-head-side">
        <p class="on-dark">From planning and design to frontend, full-stack, CMS work, testing, and deployment.</p>
        <a class="link-arrow" href="/en/services/">All services &rarr;</a>
      </div>
    </div>
    <div class="service-grid">%s</div>
  </div>
</section>
<section class="section">
  <div class="wrap about-grid">
    <div class="about-copy reveal">
      <span class="eyebrow">About me</span>
      <h2 class="sec-title">A developer who cares about how things feel to use.</h2>
      <p>I am %s, currently working as a Frontend Developer at TechForbs Services. Before that I worked as a Junior Software Developer at VAXA Infotech and interned at KN University. I am also pursuing an M.Sc. in Information Technology at BAOU through distance learning.</p>
      <p>My work spans responsive websites, web applications, WordPress and Shopify pages, and structured QA. I enjoy turning Figma designs into clean, accessible pages and checking the details that most people miss.</p>
      <div class="btn-row">
        <a class="btn btn-dark" href="/en/about/">More about me &rarr;</a>
        <a class="btn btn-ghost" href="%s" target="_blank" rel="noopener">Download resume</a>
      </div>
    </div>
    <div class="about-photo reveal">
      <img src="/assets/img/jaydeep.jpg" alt="Portrait of %s" loading="lazy">
    </div>
  </div>
</section>
<section class="section-tight">
  <div class="wrap">
    <div class="sec-head reveal">
      <div>
        <span class="eyebrow">Values</span>
        <h2 class="sec-title">How I work.</h2>
      </div>
    </div>
    <div class="cards-4">%s</div>
  </div>
</section>
<section class="dark-band section">
  <div class="wrap">
    <div class="sec-head reveal">
      <div>
        <span class="eyebrow on-dark">Insights</span>
        <h2 class="sec-title on-dark">Notes from building.</h2>
      </div>
      <div class="sec-head-side">
        <p class="on-dark">Short articles about frontend work, learning by building, and practical checklists.</p>
        <a class="link-arrow" href="/en/insights/">Read all &rarr;</a>
      </div>
    </div>
    <div class="post-grid">%s</div>
  </div>
</section>
<section class="section-tight">
  <div class="wrap">
    <div class="cta-panel reveal">
      <div>
        <span class="eyebrow">Let's work together</span>
        <h2>Have a project or role in mind?</h2>
        <p>Send me a message with what you want to build or fix, your timeline, and the best way to reach you. I reply as soon as I can.</p>
      </div>
      <div class="cta-actions">
        <a class="btn btn-primary" href="/en/contact/">Start a conversation &rarr;</a>
        <a class="btn btn-ghost" href="%s" target="_blank" rel="noopener">WhatsApp</a>
      </div>
    </div>
  </div>
</section>
""" % (
        esc(C.FULL_NAME), esc(C.EMAIL), esc(C.EMAIL), esc(C.LOCATION), C.LINKEDIN,
        esc(C.NAME), esc(C.FULL_NAME), marquee, projects_html[:len(projects_html)//2] if False else projects_html,
        services_html, esc(C.FULL_NAME), C.RESUME, esc(C.NAME), values,
        "".join(
            """<article class="post-card reveal">
  <div class="post-meta"><span>%s</span><span>%s</span></div>
  <h3><a href="/en/insights/%s/">%s</a></h3>
  <p>%s</p>
  <div class="post-foot"><a class="link-arrow" href="/en/insights/%s/">Read article &rarr;</a></div>
</article>"""
            % (esc(a["category"]), esc(a["date"]), a["slug"], esc(a["title"]), esc(a["excerpt"]), a["slug"])
            for a in C.ARTICLES
        ),
        C.WHATSAPP,
    )
    # fix: stats inserted after marquee? insert stats
    # We'll insert stats into marquee area by replacing marker
    return body.replace(marquee, marquee + stats, 1)


# ---------- Work listing ----------
def work_body():
    filters = ['all', 'web-app', 'platform', 'booking', 'portfolio']
    filter_labels = {'all': 'All', 'web-app': 'Web app', 'platform': 'Platform', 'booking': 'Booking', 'portfolio': 'Portfolio'}
    filter_btns = "".join(
        '<button class="filter-btn%s" data-filter="%s">%s</button>' % (" is-active" if f == "all" else "", f, filter_labels[f])
        for f in filters
    )
    items = "".join(
        """<article class="work-card reveal" data-work-item data-category="%s">
  <a class="work-shot" href="/en/work/%s/"><img src="%s" alt="%s" loading="lazy"><span class="work-badge">%s</span></a>
  <div class="work-body">
    <span class="work-kicker">%s</span>
    <h3><a href="/en/work/%s/">%s</a></h3>
    <p>%s</p>
    %s
    <div class="work-foot">
      <span>%s</span>
      <span class="spacer"></span>
      <a class="link-arrow" href="/en/work/%s/">Read case study &rarr;</a>
    </div>
  </div>
</article>"""
        % (
            esc(p["category"]), p["slug"], esc(p["image"]), esc(p["image_alt"]), esc(p["badge"]),
            esc(p["kicker"]), p["slug"], esc(p["title"]), esc(p["short"]), tag_list(p["tags"]),
            esc(p.get("timeline", "")), p["slug"],
        )
        for p in C.PROJECTS
    )
    return """
<section class="page-hero">
  <div class="wrap">
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/en/">Home</a><span aria-hidden>/</span><span>Work</span></nav>
    <span class="eyebrow">Portfolio</span>
    <h1 class="page-title">Work that solves real problems.</h1>
    <p class="lede">Five projects across payment automation, event management, visitor tracking, booking, and portfolio design. Each one is live and open to explore.</p>
    <div class="page-hero-foot">
      <span class="filter-count" data-work-count>%d</span>
      <span class="muted">projects</span>
    </div>
  </div>
</section>
<section class="section-tight">
  <div class="wrap">
    <div class="filter-bar" data-filter-bar>
      %s
      <span class="filter-count" data-work-count>%d</span>
    </div>
    <div class="work-grid">%s</div>
  </div>
</section>
""" % (len(C.PROJECTS), filter_btns, len(C.PROJECTS), items)


# ---------- Project detail ----------
def project_body(p):
    facts = [
        ("Role", p["role"]),
        ("Timeline", p["timeline"]),
        ("Category", p["badge"]),
        ("Stack", ", ".join(p["tags"][:4])),
    ]
    facts_html = "".join('<div class="project-fact"><span>%s</span><strong>%s</strong></div>' % (esc(k), esc(v)) for k, v in facts)
    next_cards = []
    for other in C.PROJECTS:
        if other["slug"] == p["slug"]:
            continue
        next_cards.append('<a class="next-card" href="/en/work/%s/"><span class="v-num">%s</span><h3>%s</h3><p>%s</p></a>' % (other["slug"], esc(other["badge"]), esc(other["title"]), esc(other["short"])))
    return """
<section class="project-hero">
  <div class="wrap">
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/en/">Home</a><span aria-hidden>/</span><a href="/en/work/">Work</a><span aria-hidden>/</span><span>%s</span></nav>
    <span class="project-sub">%s</span>
    <h1 class="page-title">%s</h1>
    <p class="lede">%s</p>
  </div>
</section>
<div class="wrap">
  <div class="project-cover"><img src="%s" alt="%s" loading="eager"></div>
  <div class="project-facts">%s</div>
  <div class="project-body">
    <aside class="project-aside">
      <span class="eyebrow">Overview</span>
      <h2>%s</h2>
      <p>%s</p>
      %s
      <div class="btn-row">
        <a class="btn btn-dark" href="%s" target="_blank" rel="noopener">%s &rarr;</a>
      </div>
    </aside>
    <div class="project-sections">
      <section class="project-section">
        <h2>The problem</h2>
        <p>%s</p>
      </section>
      <section class="project-section">
        <h2>What I built</h2>
        %s
      </section>
      <section class="project-section">
        <h2>How it works</h2>
        <p>%s</p>
      </section>
      <section class="project-section">
        <h2>What I learned</h2>
        <p>%s</p>
      </section>
    </div>
  </div>
  <div class="next-projects">%s</div>
</div>
""" % (
        esc(p["title"]), esc(p["kicker"]), esc(p["title"]), esc(p["summary"]),
        esc(p["image"]), esc(p["image_alt"]), facts_html,
        esc(p["title"]), esc(p["summary"]), tag_list(p["tags"]), esc(p["url"]), esc(p["url_label"]),
        esc(p["problem"]), bullets(p["built"]), esc(p["how"]), esc(p["learned"]),
        "".join(next_cards[:2]),
    )


# ---------- Services listing ----------
def services_body():
    cards = "".join(
        """<a class="service-card reveal" href="/en/services/%s/">
  <div class="service-card-top">
    <span class="num">%s</span>
    <span class="arrow-chip">&rarr;</span>
  </div>
  <h3>%s</h3>
  <p>%s</p>
  %s
</a>"""
        % (s["slug"], esc(s["num"]), esc(s["title"]), esc(s["short"]), tag_list(s["tags"]))
        for s in C.SERVICES
    )
    return """
<section class="page-hero">
  <div class="wrap">
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/en/">Home</a><span aria-hidden>/</span><span>Services</span></nav>
    <span class="eyebrow">Services</span>
    <h1 class="page-title">Eight ways I can help your project.</h1>
    <p class="lede">Planning, design, frontend, full-stack, CMS work, testing, data, and deployment. Each can be a single task or part of a larger build.</p>
  </div>
</section>
<section class="section-tight">
  <div class="wrap">
    <div class="service-grid">%s</div>
  </div>
</section>
""" % cards


# ---------- Service detail ----------
def service_body(s):
    deliverables = "".join("<li>%s</li>" % esc(x) for x in s["deliverables"])
    steps = "".join(
        '<div class="step"><span class="step-num">%s</span><div><strong>%s</strong><p>%s</p></div></div>' % (esc(s["num"]), esc(t), esc(d))
        for t, d in s["steps"]
    )
    return """
<section class="page-hero">
  <div class="wrap">
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/en/">Home</a><span aria-hidden>/</span><a href="/en/services/">Services</a><span aria-hidden>/</span><span>%s</span></nav>
    <span class="eyebrow">Service %s</span>
    <h1 class="page-title">%s</h1>
    <p class="lede">%s</p>
    <div class="page-hero-foot">
      <a class="btn btn-dark" href="/en/contact/">Discuss this service &rarr;</a>
    </div>
  </div>
</section>
<section class="section-tight">
  <div class="wrap two-col">
    <div class="story-copy reveal">
      <span class="eyebrow">Why it matters</span>
      <h2 class="sec-title">Why this service helps.</h2>
      <p>%s</p>
    </div>
    <div class="story-copy reveal">
      <span class="eyebrow">Deliverables</span>
      <h2 class="sec-title">What you get.</h2>
      <ul class="check-list">%s</ul>
    </div>
  </div>
</section>
<section class="section-tight">
  <div class="wrap">
    <div class="sec-head reveal">
      <div>
        <span class="eyebrow">Process</span>
        <h2 class="sec-title">How it works.</h2>
      </div>
    </div>
    <div class="steps">%s</div>
  </div>
</section>
<section class="section-tight">
  <div class="wrap">
    <div class="sec-head reveal">
      <div>
        <span class="eyebrow">Tools</span>
        <h2 class="sec-title">Tools I use.</h2>
      </div>
    </div>
    %s
  </div>
</section>
""" % (
        esc(s["title"]), esc(s["num"]), esc(s["title"]), esc(s["summary"]), esc(s["why"]),
        deliverables, steps, tag_list(s["tools"]),
    )


# ---------- About ----------
def about_body():
    exp = "".join(
        """<article class="exp-card reveal">
  <div class="exp-head">
    <div>
      <h3>%s</h3>
      <p class="org">%s</p>
      <p class="place">%s</p>
    </div>
    <span class="exp-when">%s</span>
  </div>
  %s
</article>"""
        % (esc(e["role"]), esc(e["org"]), esc(e["place"]), esc(e["when"]), bullets(e["bullets"]))
        for e in C.EXPERIENCE
    )
    edu = "".join(
        """<article class="edu-card%s reveal">
  <div class="edu-top">
    <span class="edu-when">%s</span>
    %s
  </div>
  <h3>%s</h3>
  <p class="org">%s</p>
  <p class="note">%s</p>
  <p class="detail">%s</p>
</article>"""
        % (
            " current" if e["current"] else "", esc(e["when"]),
            '<span class="edu-flag">Current</span>' if e["current"] else "",
            esc(e["title"]), esc(e["org"]), esc(e["note"]), esc(e["detail"]),
        )
        for e in C.EDUCATION
    )
    certs = "".join(
        """<a class="cert reveal" href="%s" target="_blank" rel="noopener">
  <span class="cert-issuer">%s</span>
  <h3>%s</h3>
  <div class="cert-foot"><span>%s</span><span>Credential: %s</span></div>
</a>"""
        % (esc(c["url"]), esc(c["issuer"]), esc(c["title"]), esc(c["date"]), esc(c["credential"]))
        for c in C.CERTS
    )
    skills = "".join(
        """<div class="skill-card reveal">
  <h3>%s</h3>
  %s
</div>"""
        % (esc(sk["title"]), tag_list(sk["items"]))
        for sk in C.SKILLS
    )
    return """
<section class="about-hero">
  <div class="wrap" style="display:contents">
    <div class="about-copy reveal">
      <span class="eyebrow">About</span>
      <h1>%s, frontend developer.</h1>
      <p class="lede">I build responsive websites and web applications, work on WordPress and Shopify pages, and check the details that make a site feel finished. I live in Ahmedabad, Gujarat, India and work remotely with teams in other cities.</p>
      <div class="btn-row">
        <a class="btn btn-dark" href="%s" target="_blank" rel="noopener">Download resume &rarr;</a>
        <a class="btn btn-ghost" href="/en/contact/">Get in touch</a>
      </div>
    </div>
    <div class="hero-visual reveal">
      <figure class="hero-photo">
        <img src="/assets/img/jaydeep.jpg" alt="Portrait of %s" width="370" height="463">
      </figure>
    </div>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <div class="sec-head reveal">
      <div>
        <span class="eyebrow">Experience</span>
        <h2 class="sec-title">Where I have worked.</h2>
      </div>
    </div>
    <div class="exp-list">%s</div>
  </div>
</section>
<section class="section-tight">
  <div class="wrap">
    <div class="sec-head reveal">
      <div>
        <span class="eyebrow">Education</span>
        <h2 class="sec-title">How I learned.</h2>
      </div>
    </div>
    <div class="edu-grid">%s</div>
  </div>
</section>
<section class="section-tight">
  <div class="wrap">
    <div class="sec-head reveal">
      <div>
        <span class="eyebrow">Certifications</span>
        <h2 class="sec-title">Credentials.</h2>
      </div>
    </div>
    <div class="cert-list">%s</div>
  </div>
</section>
<section class="section-tight">
  <div class="wrap">
    <div class="sec-head reveal">
      <div>
        <span class="eyebrow">Skills</span>
        <h2 class="sec-title">Tools and technologies.</h2>
      </div>
    </div>
    <div class="skills-grid">%s</div>
  </div>
</section>
""" % (esc(C.FULL_NAME), C.RESUME, esc(C.NAME), exp, edu, certs, skills)


# ---------- Contact ----------
def contact_body():
    side = """
<div class="contact-side">
  <a class="contact-card" href="mailto:%s">
    <span class="contact-ic">@</span>
    <div class="cc-body"><span>Email</span><b>%s</b><small>Best for detailed messages</small></div>
  </a>
  <a class="contact-card" href="tel:%s">
    <span class="contact-ic">#</span>
    <div class="cc-body"><span>Phone</span><b>%s</b><small>Calls during working hours</small></div>
  </a>
  <a class="contact-card" href="%s" target="_blank" rel="noopener">
    <span class="contact-ic">W</span>
    <div class="cc-body"><span>WhatsApp</span><b>%s</b><small>Fastest for quick questions</small></div>
  </a>
  <a class="contact-card" href="%s" target="_blank" rel="noopener">
    <span class="contact-ic">in</span>
    <div class="cc-body"><span>LinkedIn</span><b>chavda-jaydeepsinh</b><small>Professional network</small></div>
  </a>
  <div class="contact-note">
    <span class="eyebrow">Note</span>
    <p>I currently work full-time at TechForbs. For freelance work or full-time opportunities, send the details and I will get back to you.</p>
  </div>
</div>
""" % (esc(C.EMAIL), esc(C.EMAIL), C.PHONE_TEL, esc(C.PHONE_DISPLAY), C.WHATSAPP, esc(C.PHONE_DISPLAY), C.LINKEDIN)
    project_types = ["Website", "Web app", "Full-stack", "WordPress / Shopify", "Other"]
    pt_opts = "".join('<option value="%s">%s</option>' % (esc(x), esc(x)) for x in project_types)
    form = """
<div class="form-card">
  <div class="form-card-head">
    <h2>Send a message</h2>
    <p>Tell me what you want to build or fix, your timeline, and how to reach you.</p>
  </div>
  <form class="contact-form" data-contact-form novalidate>
    <div class="form-grid">
      <label class="field" data-field="name">
        <span class="label-row"><span>Name</span></span>
        <input type="text" name="name" placeholder="Your name" required>
        <span class="err"></span>
      </label>
      <label class="field" data-field="email">
        <span class="label-row"><span>Email</span></span>
        <input type="email" name="email" placeholder="you@example.com" required>
        <span class="err"></span>
      </label>
      <label class="field" data-field="company">
        <span class="label-row"><span>Company / project</span></span>
        <input type="text" name="company" placeholder="Company or project name" required>
        <span class="err"></span>
      </label>
      <label class="field" data-field="projectType">
        <span class="label-row"><span>Project type</span></span>
        <select name="projectType" required>
          <option value="">Choose one</option>
          %s
        </select>
        <span class="err"></span>
      </label>
      <label class="field full" data-field="message">
        <span class="label-row"><span>Message</span><small>min 30 chars</small></span>
        <textarea name="message" placeholder="What do you want to build or fix?" required></textarea>
        <span class="err"></span>
      </label>
    </div>
    <div class="radio-row">
      <label class="radio-pill"><input type="radio" name="contactPref" value="Email" checked> Email</label>
      <label class="radio-pill"><input type="radio" name="contactPref" value="WhatsApp"> WhatsApp</label>
    </div>
    <label class="consent">
      <input type="checkbox" name="consent">
      <span>I agree to be contacted about this enquiry. See the <a href="/en/privacy/">privacy policy</a>.</span>
    </label>
    <label class="hp" aria-hidden="true"><input type="text" name="website" tabindex="-1" autocomplete="off"></label>
    <div class="form-foot">
      <button class="btn btn-dark" type="submit">Send message &rarr;</button>
      <span class="form-note" data-form-note></span>
    </div>
  </form>
  <div class="form-success" data-form-success hidden>
    <div class="big">&check;</div>
    <h3>Message sent.</h3>
    <p>Thank you. I will get back to you as soon as I can.</p>
  </div>
</div>
""" % pt_opts
    faqs = "".join(
        '<details class="faq-item"><summary class="faq-q">%s<span class="faq-icon">+</span></summary><div class="faq-a">%s</div></details>' % (esc(q), esc(a))
        for q, a in C.FAQ_CONTACT
    )
    return """
<section class="page-hero">
  <div class="wrap">
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/en/">Home</a><span aria-hidden>/</span><span>Contact</span></nav>
    <span class="eyebrow">Contact</span>
    <h1 class="page-title">Let's talk about your project.</h1>
    <p class="lede">Send a message with what you want to build or fix, your timeline, and the best way to reach you. I reply as soon as I can.</p>
  </div>
</section>
<section class="section-tight">
  <div class="wrap contact-layout">
    %s
    %s
  </div>
</section>
<section class="section-tight">
  <div class="wrap">
    <div class="sec-head reveal">
      <div>
        <span class="eyebrow">FAQ</span>
        <h2 class="sec-title">Common questions.</h2>
      </div>
    </div>
    <div class="faq-list">%s</div>
  </div>
</section>
""" % (side, form, faqs)


# ---------- Insights listing ----------
def insights_body():
    cards = "".join(
        """<article class="post-card reveal">
  <div class="post-meta"><span>%s</span><span>%s</span></div>
  <h3><a href="/en/insights/%s/">%s</a></h3>
  <p>%s</p>
  <div class="post-foot"><span>%s</span><a class="link-arrow" href="/en/insights/%s/">Read article &rarr;</a></div>
</article>"""
        % (esc(a["category"]), esc(a["date"]), a["slug"], esc(a["title"]), esc(a["excerpt"]), esc(a["read"]), a["slug"])
        for a in C.ARTICLES
    )
    return """
<section class="page-hero">
  <div class="wrap">
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/en/">Home</a><span aria-hidden>/</span><span>Insights</span></nav>
    <span class="eyebrow">Insights</span>
    <h1 class="page-title">Notes from building.</h1>
    <p class="lede">Short articles about frontend work, learning by building, and practical checklists.</p>
  </div>
</section>
<section class="section-tight">
  <div class="wrap">
    <div class="post-grid">%s</div>
  </div>
</section>
""" % cards


# ---------- Insight article ----------
def article_body(a):
    proj = next((p for p in C.PROJECTS if p["slug"] == a["related"]), None)
    related_html = ""
    if proj:
        related_html = '<a class="next-card" href="/en/work/%s/"><span class="v-num">%s</span><h3>%s</h3><p>%s</p></a>' % (proj["slug"], esc(proj["badge"]), esc(proj["title"]), esc(proj["short"]))
    return """
<section class="article-hero">
  <div class="wrap">
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/en/">Home</a><span aria-hidden>/</span><a href="/en/insights/">Insights</a><span aria-hidden>/</span><span>%s</span></nav>
    <span class="eyebrow">%s</span>
    <h1 class="display">%s</h1>
    <div class="article-meta"><span>%s</span><span>%s</span></div>
  </div>
</section>
<section class="section-tight">
  <div class="wrap article-layout">
    <article class="prose">
      <p>This article shares a practical checklist I use in my day-to-day frontend work. The points below come from real projects, not theory.</p>
      <h2>Start with structure</h2>
      <p>Before styling, I check that the page has a clear heading order, semantic landmarks, and that every interactive element has a visible focus state. This catches most accessibility issues early.</p>
      <h2>Check real content</h2>
      <p>Placeholder text hides problems. I always test with the real copy, including long titles and missing images, so the layout holds up.</p>
      <h2>Test on small screens</h2>
      <p>I resize the browser to a narrow width and scroll through the whole page. Spacing, wrapping, and tap targets usually need a few fixes.</p>
      <h2>Verify links and redirects</h2>
      <p>Every link should go where it says it does. I check internal links, external links, and any redirects before handing over.</p>
      <h2>Compare against the design</h2>
      <p>I put the built page next to the Figma file and look for spacing, colour, and typography differences. Small details add up.</p>
      <p>If you found this useful, feel free to reach out. I am happy to talk about frontend work, QA, or your project.</p>
    </article>
    <aside class="article-aside">
      <div class="aside-card">
        <span class="eyebrow">About the author</span>
        <h3>%s</h3>
        <p>Frontend Developer at TechForbs Services, Ahmedabad.</p>
        <a class="link-arrow" href="/en/about/">About me &rarr;</a>
      </div>
      %s
    </aside>
  </div>
</section>
""" % (esc(a["title"]), esc(a["category"]), esc(a["title"]), esc(a["date"]), esc(a["read"]), esc(C.NAME), related_html)


# ---------- Privacy / Terms ----------
def legal_body(title, updated, paragraphs):
    body_paras = "".join("<p>%s</p>" % esc(p) for p in paragraphs)
    return """
<section class="page-hero">
  <div class="wrap">
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/en/">Home</a><span aria-hidden>/</span><span>%s</span></nav>
    <span class="eyebrow">Legal</span>
    <h1 class="page-title">%s</h1>
    <div class="legal-meta"><span>Updated %s</span><span>%s</span></div>
  </div>
</section>
<section class="section-tight">
  <div class="wrap legal-layout">
    <article class="prose">%s</article>
  </div>
</section>
""" % (esc(title), esc(title), esc(updated), esc(C.EMAIL), body_paras)


PRIVACY_PARAS = [
    "This website is the portfolio of Jaydeepsinh Chavda. It is provided for information about his work, skills, and professional background.",
    "If you contact him through the contact form, the information you submit (name, email, company, project type, message, and contact preference) is stored to respond to your enquiry. It is not sold or shared with third parties.",
    "The site may use basic technical logs (such as request paths and browser type) for security and maintenance. No analytics or tracking cookies are set by this site.",
    "You can request that your submitted information be deleted by emailing chavdajaydeep128@gmail.com.",
    "Links to third-party sites (such as project demos and certification providers) are provided for convenience. Their privacy practices are their own.",
]

TERMS_PARAS = [
    "By using this website you agree to these terms. The content is provided for information and portfolio purposes.",
    "All project descriptions, images, and text on this site belong to Jaydeepsinh Chavda unless stated otherwise. You may not reuse them without permission.",
    "The contact form is provided to make professional enquiries. Please do not submit unlawful, abusive, or spam content.",
    "Project links point to external sites that are maintained by their owners. Jaydeepsinh Chavda is not responsible for their content or availability.",
    "These terms may be updated from time to time. The updated version will be posted on this page.",
]


def main():
    # Home
    write_page("index.html", page("Jaydeepsinh Chavda - Frontend Developer", home_body(), "/en/", "Portfolio of Jaydeepsinh Chavda, frontend developer in Ahmedabad, India.", "/"))
    # Work listing
    write_page("work/index.html", page("Work - Jaydeepsinh Chavda", work_body(), "/en/work/", "Selected projects by Jaydeepsinh Chavda.", "/work/"))
    # Project details
    for p in C.PROJECTS:
        write_page("work/%s/index.html" % p["slug"], page("%s - Jaydeepsinh Chavda" % p["title"], project_body(p), "/en/work/", p["short"], "/work/%s/" % p["slug"]))
    # Services listing
    write_page("services/index.html", page("Services - Jaydeepsinh Chavda", services_body(), "/en/services/", "Services offered by Jaydeepsinh Chavda.", "/services/"))
    # Service details
    for s in C.SERVICES:
        write_page("services/%s/index.html" % s["slug"], page("%s - Jaydeepsinh Chavda" % s["title"], service_body(s), "/en/services/", s["short"], "/services/%s/" % s["slug"]))
    # About
    write_page("about/index.html", page("About - Jaydeepsinh Chavda", about_body(), "/en/about/", "About Jaydeepsinh Chavda, frontend developer.", "/about/"))
    # Contact
    write_page("contact/index.html", page("Contact - Jaydeepsinh Chavda", contact_body(), "/en/contact/", "Contact Jaydeepsinh Chavda.", "/contact/"))
    # Insights listing
    write_page("insights/index.html", page("Insights - Jaydeepsinh Chavda", insights_body(), "/en/insights/", "Articles by Jaydeepsinh Chavda.", "/insights/"))
    # Articles
    for a in C.ARTICLES:
        write_page("insights/%s/index.html" % a["slug"], page("%s - Jaydeepsinh Chavda" % a["title"], article_body(a), "/en/insights/", a["excerpt"], "/insights/%s/" % a["slug"]))
    # Privacy
    write_page("privacy/index.html", page("Privacy Policy - Jaydeepsinh Chavda", legal_body("Privacy Policy", "December 2026", PRIVACY_PARAS), "/en/privacy/", "Privacy policy.", "/privacy/"))
    # Terms
    write_page("terms/index.html", page("Terms of Use - Jaydeepsinh Chavda", legal_body("Terms of Use", "December 2026", TERMS_PARAS), "/en/terms/", "Terms of use.", "/terms/"))
    print("done")


if __name__ == "__main__":
    main()
