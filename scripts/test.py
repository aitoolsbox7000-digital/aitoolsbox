"""Validate catalogue, crawlable paths, unique metadata, and sitemap."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
tools=json.loads((ROOT/'data/tools.json').read_text())
assert len(tools)==120
assert len({t['slug'] for t in tools})==120
assert len({t['category'] for t in tools})==12
assert all(urlsplit(t['url']).scheme=='https' and urlsplit(t['url']).netloc for t in tools)
assert all(t['pricing'] in ['Free','Freemium','Paid','Free / Self-hosted'] for t in tools)
class Parser(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[];self.canon=None;self.desc=None;self.h1=0
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        for key in ['href','src']:
            if key in d: self.links.append(d[key])
        if tag=='link' and d.get('rel')=='canonical': self.canon=d.get('href')
        if tag=='meta' and d.get('name')=='description': self.desc=d.get('content')
        if tag=='h1': self.h1+=1
pages=list(ROOT.rglob('index.html'))
assert len(pages)==134
canonical=set()
for p in pages:
    parser=Parser();parser.feed(p.read_text())
    assert parser.h1==1,p
    assert parser.desc and parser.canon,p
    assert parser.canon not in canonical,p
    canonical.add(parser.canon)
    for link in parser.links:
        u=urlsplit(link)
        if u.scheme or u.netloc or not u.path: continue
        file=(p.parent/unquote(u.path)).resolve()
        assert file.exists(),(p,link)
sitemap=ET.parse(ROOT/'sitemap.xml')
assert {x.text for x in sitemap.findall('.//{*}loc')}==canonical
print('PASS: 120 unique tools, 12 categories, 134 indexable pages, metadata, internal links, sitemap, official URL syntax.')
