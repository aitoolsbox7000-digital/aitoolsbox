#!/usr/bin/env python3
"""Build static HTML pages from the editable, pipe-delimited catalogue."""
from pathlib import Path
from collections import OrderedDict
import html, json, re, os, urllib.parse
from datetime import date

ROOT = Path(__file__).resolve().parents[1]
BASE = os.environ.get("SITE_URL", "https://aitoolsbox7000-digital.github.io/aitoolsbox/").rstrip("/") + "/"
REPO = "https://github.com/aitoolsbox7000-digital/aitoolsbox"
e = lambda x: html.escape(str(x), quote=True)
slug = lambda x: re.sub(r"[^a-z0-9]+", "-", x.lower()).strip("-")
catalogue = []
for line in (ROOT / "data/tools.txt").read_text(encoding="utf-8").splitlines():
    if not line.strip() or line.startswith("#"): continue
    cat, name, url, price, desc, best, caps = line.split("|")
    catalogue.append(dict(category=cat,name=name,url=url,pricing=price,description=desc,best_for=best,capabilities=caps.split(";"),slug=slug(name)))
assert len(catalogue) >= 100
assert len({x["slug"] for x in catalogue}) == len(catalogue)
guides = json.loads((ROOT / "data/guides.json").read_text(encoding="utf-8"))
reviewed_prices = json.loads((ROOT / "data/pricing-reviewed.json").read_text(encoding="utf-8"))
assert set(guides) == {t["name"] for t in catalogue}, "Missing or orphan guide"
for tool in catalogue:
    guide = guides[tool["name"]]
    assert len(guide["steps"]) == 3
    tool["example"] = guide["example"]
    tool["steps"] = guide["steps"]
    tool["pricing_review"] = reviewed_prices.get(tool["name"])
groups = OrderedDict()
for tool in catalogue: groups.setdefault(tool["category"], []).append(tool)
icons = ["✦","✎","◈","▷","⌘","♫","↝","↗","▤","⌕","▧","◎"]
colors = [("#e0f2e9","#1d7954"),("#e8e6fb","#6251af"),("#f9e7ed","#ae4568"),("#dff1fa","#24769a"),("#e6eef8","#496785"),("#ffeade","#a75c31"),("#e2f4da","#4d782c"),("#f9ecd7","#977338"),("#e8e5fa","#65509e"),("#e2eef1","#376478"),("#f8e4f2","#a34d8e"),("#dff0e6","#307a5c")]
category_meta = {cat:(icons[i],colors[i]) for i,cat in enumerate(groups)}
( ROOT / "data/tools.json").write_text(json.dumps(catalogue,ensure_ascii=False,indent=2)+"\n")
pages = []
def write(path,content):
    file=ROOT/path
    file.parent.mkdir(parents=True,exist_ok=True)
    file.write_text(content,encoding="utf-8")
    pages.append(path)
def path_url(path):
    return BASE + ("" if path=="index.html" else path.removesuffix("index.html"))
def brand(prefix):
    return f'<a class="brand" href="{prefix}index.html" aria-label="AItoolsbox home"><span class="brand-mark" aria-hidden="true">✦</span><span>AItools<em>box</em></span></a>'
def header(prefix, directory=False):
    saved = '<button class="btn" id="saved-toggle" aria-pressed="false">☆ Saved <span class="saved-count">0</span></button>' if directory else f'<a class="btn" href="{prefix}index.html?saved=1#directory">☆ Saved <span class="saved-count">0</span></a>'
    return f'''<a class="skip-link" href="#main">Skip to content</a><header class="site-header"><div class="container header-inner">{brand(prefix)}<nav class="nav" aria-label="Main navigation"><a href="{prefix}index.html#directory">Explore tools</a><a href="{prefix}categories/automation/index.html">Automation</a><a href="{prefix}categories/marketing-seo/index.html">Marketing &amp; SEO</a><a href="{prefix}about/index.html">About</a></nav><div class="header-actions">{saved}<a class="btn primary repo-btn" href="{prefix}about/index.html#contribute">Suggest a tool ↗</a></div></div></header>'''
def footer(prefix):
    return f'''<footer class="site-footer"><div class="container footer-inner"><div>{brand(prefix)}<p>An independent directory for discovering AI, automation and productivity tools. Pricing labels are indicative; always confirm current plans on the official website.</p></div><div class="footer-links"><a href="{prefix}index.html">Directory</a><a href="{prefix}about/index.html">About &amp; methodology</a><a href="{prefix}about/index.html#privacy">Privacy</a><a href="{prefix}sitemap.xml">Sitemap</a></div></div></footer>'''
def page(path,title,desc,body,prefix="",schema=None,directory=False,noindex=False):
    canonical=path_url(path)
    structured=f'<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False).replace("</","<\\/")}</script>' if schema else ""
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{e(canonical)}"><meta name="robots" content="{'noindex, follow' if noindex else 'index, follow'}"><meta name="theme-color" content="#146d51"><meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{e(canonical)}"><link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{prefix}assets/styles.css">{structured}<script defer src="{prefix}assets/app.js"></script></head><body>{header(prefix,directory and path=="index.html")}<main id="main">{body}</main>{footer(prefix)}</body></html>'''
def logo(tool,big=False):
    words=re.findall(r"[A-Za-z0-9]+", tool["name"])
    abbr=(words[0][:2] if len(words)==1 else "".join(w[0] for w in words[:2])).upper()
    bg,fg=category_meta[tool["category"]][1]
    return f'<span class="tool-logo{" big" if big else ""}" aria-hidden="true" style="--tool-bg:{bg};--tool-fg:{fg}">{e(abbr)}</span>'
def tags(t):
    return f'<div class="tag-row"><span class="price-tag" data-price="{e(t["pricing"])}">{e(t["pricing"])}</span><span class="category-tag">{e(t["category"])}</span></div>'
def card(t,prefix):
    detail=f'{prefix}tools/{t["slug"]}/index.html'
    search=" ".join([t["name"],t["description"],t["best_for"],t["category"],t["pricing"],t["example"],*t["capabilities"]])
    return f'''<article class="tool-card" data-name="{e(t["name"])}" data-slug="{t["slug"]}" data-price="{e(t["pricing"])}" data-search="{e(search)}"><div class="card-top">{logo(t)}<button class="bookmark" data-slug="{t["slug"]}" aria-label="Save tool" aria-pressed="false">☆</button></div><h3 class="tool-title"><a href="{detail}">{e(t["name"])}</a></h3>{tags(t)}<p class="tool-description">{e(t["description"])}</p><div class="card-bottom"><a href="{detail}">View details <span aria-hidden="true">→</span></a><a class="visit" href="{e(t["url"])}" target="_blank" rel="noopener noreferrer">Website ↗</a></div></article>'''
def searchbar(placeholder):
    return f'<form class="search-wrap" id="search-form" role="search"><span class="search-symbol" aria-hidden="true">⌕</span><input id="search" aria-label="Search tools" type="search" placeholder="{e(placeholder)}" autocomplete="off"><button class="btn primary" type="submit">Search</button></form>'
def sidebar(prefix,current=None):
    links=[(None,"All tools","▦",len(catalogue))]+[(c,c,category_meta[c][0],len(g)) for c,g in groups.items()]
    htmls=[];options=[]
    for key,label,icon,count in links:
        href=prefix+("index.html#directory" if key is None else f"categories/{slug(key)}/index.html")
        active=key==current
        htmls.append(f'<a class="category-link{" active" if active else ""}" href="{href}" {"aria-current=\"page\"" if active else ""}><span class="category-icon" aria-hidden="true">{icon}</span>{e(label)}<span class="category-count">{count}</span></a>')
        options.append(f'<option value="{href}" {"selected" if active else ""}>{e(label)} ({count})</option>')
    return '<aside class="sidebar"><div class="sidebar-inner"><h2 class="side-top">Categories</h2><nav class="category-list" aria-label="Tool categories">'+''.join(htmls)+'</nav><div class="sidebar-foot">Explore tools by purpose. Each listing links to the official product website.</div></div></aside>', '<select class="mobile-category" id="category-select" aria-label="Browse categories">'+''.join(options)+'</select>'
def directory(items,prefix,current=None):
    side,mobile=sidebar(prefix,current)
    title="All AI tools" if current is None else current+" tools"
    chips=''.join(f'<button class="pricing-chip{" active" if value=="all" else ""}" data-filter="{value}" aria-pressed="{str(value=="all").lower()}">{label}</button>' for value,label in [("all","All pricing"),("free","Free / self-hosted"),("Freemium","Freemium"),("Paid","Paid")])
    return f'''<section class="directory" id="directory">{side}<div class="results">{mobile}<div class="directory-head"><div><h2 id="directory-title" data-default="{e(title)}">{e(title)}</h2><p id="result-count" aria-live="polite">Showing {len(items)} tools</p></div><div class="view-switch" aria-label="Tool layout"><button class="active" data-view="grid" aria-label="Grid view" aria-pressed="true">▦</button><button data-view="list" aria-label="List view" aria-pressed="false">☰</button></div></div><div class="filters"><div class="filter-group"><span class="filter-label">Pricing:</span>{chips}</div><label class="sort">Sort by <select id="sort"><option value="featured">Recommended</option><option value="az">Name A–Z</option><option value="za">Name Z–A</option><option value="price">Pricing type</option></select></label></div><div class="tool-grid" id="tools-grid">{''.join(card(t,prefix) for t in items)}</div><div class="empty-state" id="empty" hidden><h3>No matching tools</h3><p>Try a different search, change the pricing filter, or explore all tools.</p><button class="btn primary" id="clear-filters">Clear filters</button></div><div class="more-area"><button class="btn large" id="load-more" hidden>Load more tools ↓</button></div></div></section>'''
def listing_schema(items,name,path):
    return {"@context":"https://schema.org","@type":"CollectionPage","name":name,"url":path_url(path),"mainEntity":{"@type":"ItemList","numberOfItems":len(items),"itemListElement":[{"@type":"ListItem","position":i+1,"name":t["name"],"url":BASE+"tools/"+t["slug"]+"/"} for i,t in enumerate(items)]}}
# Deliberately interleave categories so homepage covers multiple workflows above the fold.
priority=["chatgpt","claude","midjourney","zapier","github-copilot","runway","elevenlabs","perplexity","make","canva","surfer","n8n"]
by_slug={t["slug"]:t for t in catalogue}
featured=[by_slug[s] for s in priority]
featured += [t for i in range(max(map(len,groups.values()))) for g in groups.values() for t in g[i:i+1] if t["slug"] not in priority]
quick=''.join(f'<a href="categories/{slug(c)}/index.html">{e(label)}</a>' for c,label in [('Writing & Content','Writing'),('Image Generation','Images'),('Video','Video'),('Automation','Automation'),('Marketing & SEO','SEO')])
hero_links=""
for cat, tool_id, sub in [("Automation","zapier","Connect apps & automate workflows"),("Image Generation","midjourney","Generate and edit creative visuals"),("Coding","github-copilot","Build faster with AI assistance")]:
    t=by_slug[tool_id]
    hero_links+=f'<a class="feature-link" href="categories/{slug(cat)}/index.html">{logo(t)}<span><strong>{e(cat)} · {len(groups[cat])} tools</strong><small>{e(sub)}</small></span><span class="arrow" aria-hidden="true">↗</span></a>'
home=f'''<div class="container"><section class="hero"><div class="hero-content"><div class="eyebrow"><span class="live-dot"></span>{len(catalogue)} curated tools · {len(groups)} categories</div><h1>Discover the right<br> <span>AI tools</span> for your work.</h1><p>Find the right AI and automation software, compare free and paid access, and learn how to get started with a practical example for each tool.</p>{searchbar("Search tools, categories, or use cases…")}<div class="quick-links">Popular: {quick}</div></div><div class="hero-feature"><span class="feature-kicker">Explore by what you need</span><div class="feature-list">{hero_links}</div></div></section>{directory(featured,"")}</div>'''
write("index.html",page("index.html",f"AItoolsbox – Discover {len(catalogue)} AI & Automation Tools","Explore an independent AI tools directory with writing, image, video, coding, audio, SEO and automation tools. Compare pricing models and visit official websites.",home,schema=listing_schema(featured,"AItoolsbox AI tools directory","index.html"),directory=True))
for cat,items in groups.items():
    p=f"categories/{slug(cat)}/index.html";prefix="../../"
    desc=f"Explore {len(items)} {cat.lower()} tools with descriptions, pricing models, step-by-step starting guides, and official website links."
    content=f'<div class="container"><div class="bread"><a href="../../index.html">Home</a><span>›</span><span>{e(cat)}</span></div><section class="category-heading"><h1>{e(cat)} tools</h1><p>{e(desc)}</p>{searchbar("Search "+cat.lower()+" tools…")}</section>{directory(items,prefix,cat)}</div>'
    write(p,page(p,f"{cat} AI Tools | AItoolsbox",desc,content,prefix,listing_schema(items,cat+" tools",p),directory=True))
pricing_text={"Freemium":"An entry-level free option or limited free access may be available, with paid plans for expanded usage or features.","Paid":"Usually requires a paid subscription or purchase for ongoing use. A trial or demo may be available.","Free":"A free option is available; limits, usage rules, and additional paid services may apply.","Free / Self-hosted":"A free or locally hosted option is available under applicable terms. Cloud hosting, infrastructure, licenses or additional services may carry costs."}
for t in catalogue:
    p=f'tools/{t["slug"]}/index.html';prefix="../../"
    cat_url=f'{prefix}categories/{slug(t["category"])}/index.html'
    feature_html="".join(f"<li>{e(x)}</li>" for x in t["capabilities"])
    steps_html="".join(f'<li>{e(step)}.</li>' for step in t["steps"])
    usage_guide=f'<section class="detail-panel quickstart" aria-labelledby="guide-title"><div class="guide-label">GET STARTED</div><h2 id="guide-title">How to use {e(t["name"])}</h2><p class="guide-example"><strong>Try this:</strong> {e(t["example"])}.</p><ol class="guide-steps">{steps_html}</ol><p class="muted">Example workflow, not a tested product walkthrough. Interface, access and capabilities can vary. See the provider for current instructions.</p></section>'
    review=t["pricing_review"]
    plan_review=(f'<p class="plan-review"><strong>Plan information</strong><br>{e(review["plans"])}</p><a class="btn" href="{e(review["source"])}" target="_blank" rel="noopener noreferrer">Official plan information</a><p class="muted">Plan categories reviewed on 1 Jan 2027 (IST); exact costs and limits are not guaranteed.</p>' if review else f'<p class="plan-review"><strong>Plan review pending</strong><br>This pricing label comes from the initial directory and has not yet been rechecked against the provider. Confirm before paying.</p><a class="btn" href="{e(t["url"])}" target="_blank" rel="noopener noreferrer">Visit provider to check plans</a>')
    similar=[x for x in groups[t["category"]] if x is not t][:3]
    content=f'''<div class="container"><nav class="bread" aria-label="Breadcrumb"><a href="../../index.html">Home</a><span>›</span><a href="{cat_url}">{e(t["category"])}</a><span>›</span><span>{e(t["name"])}</span></nav><section class="detail-hero"><div class="detail-title">{logo(t,True)}<div><h1>{e(t["name"])}</h1>{tags(t)}<p>{e(t["description"])}</p></div></div><div class="detail-actions"><a class="btn primary large" href="{e(t["url"])}" target="_blank" rel="noopener noreferrer">Visit official website ↗</a><button class="btn bookmark" data-slug="{t["slug"]}" aria-label="Save tool" aria-pressed="false">☆</button></div></section><div class="detail-grid"><section class="detail-panel"><h2>What is {e(t["name"])}?</h2><p>{e(t["description"])}</p><h2>Key capabilities</h2><ul>{feature_html}</ul><h2 style="margin-top:24px">Best suited for</h2><p>{e(t["best_for"])}.</p></section><section class="detail-panel"><h2>Pricing &amp; availability</h2><div class="tag-row"><span class="price-tag" data-price="{e(t["pricing"])}">{e(t["pricing"])}</span></div><p style="margin-top:13px">{e(pricing_text[t["pricing"]])}</p>{plan_review}<p class="muted">Confirm exact prices, usage limits, regions and included features with the provider.</p></section></div>{usage_guide}<section class="related"><h2>Explore similar tools</h2><div class="tool-grid">{''.join(card(x,prefix) for x in similar)}</div><p><a class="btn" href="{cat_url}">Browse all {e(t["category"].lower())} tools →</a></p></section></div>'''
    schema={"@context":"https://schema.org","@type":"WebPage","name":f'{t["name"]} – AI tool overview',"description":t["description"],"url":path_url(p),"about":{"@type":"SoftwareApplication","name":t["name"],"url":t["url"],"description":t["description"],"applicationCategory":t["category"]}}
    write(p,page(p,f'{t["name"]}: Features, Pricing & How to Use | AItoolsbox',f'{t["description"]} Explore capabilities, pricing, a practical starting workflow and the official website.',content,prefix,schema))
about='''<div class="container"><article class="static-page"><h1>About AItoolsbox</h1><p>AItoolsbox is an independently organized library of AI, automation and digital productivity tools. It helps individuals, creators, developers, marketers and businesses discover relevant software and find official product websites.</p><h2>How listings are organized</h2><p>Tools are grouped by their primary use case. Each page includes an original summary, representative capabilities, the intended audience, a pricing model, a three-step example workflow and an official product link. The workflows are starting points rather than independently tested tutorials. Pricing review status is shown on every listing. Some tools are broader workflow platforms rather than exclusively AI products.</p><h2>Understanding pricing labels</h2><ul><li><strong>Free:</strong> A free option exists, subject to provider limits.</li><li><strong>Freemium:</strong> Limited free access and additional paid features may be offered.</li><li><strong>Paid:</strong> Continued access usually requires payment; some products may offer trials.</li><li><strong>Free / Self-hosted:</strong> Free or locally hosted options are available; other costs may apply.</li></ul><p>These are indicative classifications, not live price quotes. Product details and availability may change. Verify pricing and suitability on the official product website before subscribing.</p><h2 id="contribute">Suggest a tool or correction</h2><p>Contribute to the directory by proposing a tool, a factual correction or a pricing update through the project's GitHub repository once it is published. Include the tool name, its official website, category and a concise description.</p><h2 id="privacy">Privacy</h2><p>This static website does not require an account. Saved tools are stored locally in your browser. External links lead to third-party sites with their own privacy policies. Hosting providers may process standard connection logs.</p><h2>Frequently asked questions</h2><div class="faq"><details><summary>What is an AI tool directory?</summary><p>A searchable catalog of software which uses AI or automation to assist with tasks like writing, design, coding, research and business workflows.</p></details><details><summary>Are all the tools free?</summary><p>No. AItoolsbox includes free, freemium, paid and self-hosted products. Check each provider for current terms.</p></details><details><summary>Does AItoolsbox provide the tools directly?</summary><p>No. This is an independent discovery directory linking to official websites.</p></details></div><p><a class="btn primary" href="../index.html">Explore the directory</a></p></article></div>'''
write("about/index.html",page("about/index.html","About AItoolsbox – AI Tool Directory & Methodology","Learn how AItoolsbox categorizes AI and automation tools, explains pricing models and handles privacy.",about,"../"))
sitemap='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"".join(f"  <url><loc>{e(path_url(p))}</loc></url>\n" for p in pages)+"</urlset>\n"
(ROOT/"sitemap.xml").write_text(sitemap,encoding="utf-8")
(ROOT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
(ROOT/".nojekyll").touch()
notfound='''<div class="container"><article class="static-page"><h1>Page not found</h1><p>The tool or category you were looking for could not be found.</p><a class="btn primary" href="'''+BASE+'''">Return to AItoolsbox</a></article></div>'''
(ROOT/"404.html").write_text(page("404.html","Page not found | AItoolsbox","This page does not exist.",notfound,BASE,noindex=True),encoding="utf-8")
print(f"Generated {len(pages)} indexable pages, {len(catalogue)} tools, {len(groups)} categories.")

