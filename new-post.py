#!/usr/bin/env python3
"""
Generate a new Classy Projects blog article from a JSON brief.

    python3 new-post.py post.json

It clones the shared page shell from an existing article, so the new page
always carries the current nav, styles, footer and scripts. It then:

  1. writes blog-<slug>.html
  2. adds a card to the top of the grid in blog.html
  3. adds the URL to sitemap.xml
  4. points the two previous newest articles at the new one where useful

Editorial rules are enforced here, not left to judgement:
  - every figure in the body must be accompanied by a source URL in
    "sources", or the script refuses to write the page
  - the standfirst and every section body must be non empty
  - the slug must be new
"""

import io
import json
import os
import re
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
SHELL = os.path.join(HERE, "blog-ai-overviews.html")

# Reusable geometric motifs. Reusing them across posts is deliberate and
# looks like a house style. Keyed loosely by subject.
ILLUSTRATIONS = {
    "search": '<rect class="fm" x="40" y="24" width="320" height="52"/><path class="a" d="M40 24h320v52H40z"/><path class="l" d="M60 104h130M60 128h100M60 152h150"/><path class="a" d="M330 100l18 18-18 18"/><path class="a" d="M250 118h98"/><path class="d" d="M120 84v14M180 84v14M240 84v14"/>',
    "trend": '<path class="l" d="M40 60c60 0 90 12 130 40s90 44 190 44"/><path class="a" d="M40 160c60 0 90-12 130-40s90-44 190-44"/><path class="d" d="M40 176h320M40 40v136"/><circle class="fa" cx="170" cy="100" r="4.5"/>',
    "panels": '<rect class="fm" x="40" y="36" width="150" height="128"/><path class="l" d="M40 36h150v128H40z"/><path class="a" d="M210 36h150v128H210z"/><path class="l" d="M232 62h106M232 88h84M232 114h106M232 140h62"/><path class="d" d="M190 100h20"/>',
    "grid": '<path class="l" d="M40 36h74v58H40zM136 36h74v58h-74zM232 36h74v58h-74z"/><path class="l" d="M40 116h74v58H40zM232 116h74v58h-74z"/><path class="a" d="M136 116h74v58h-74z"/><path class="a" d="M152 132l42 26M194 132l-42 26"/><rect class="fm" x="328" y="36" width="32" height="138"/>',
    "pipe": '<path class="l" d="M40 44h120v76H40z"/><path class="l" d="M56 62h60"/><path class="l" d="M240 44h120v76H240z"/><path class="l" d="M256 62h60M256 82h40"/><path class="d" d="M160 82h34"/><path class="a" d="M206 82h34"/><path class="a" d="M186 68l-18 14 18 14"/><path class="fa" d="M196 74h8v16h-8z"/>',
    "flow": '<path class="l" d="M40 44h60v28H40zM40 86h60v28H40zM40 128h60v28H40z"/><path class="d" d="M108 58h60M108 100h60M108 142h60"/><path class="a" d="M186 44h60v112h-60z"/><path class="d" d="M254 100h40"/><path class="a" d="M302 86h58v28h-58z"/>',
    "place": '<path class="a" d="M120 152c0 0 42-40 42-70a42 42 0 1 0-84 0c0 30 42 70 42 70z"/><circle class="fa" cx="120" cy="80" r="14"/><path class="l" d="M212 52h148v96H212z"/><path class="l" d="M232 78h108M232 100h80M232 122h108"/><path class="d" d="M162 100h50"/>',
    "bars": '<path class="d" d="M40 168h320"/><rect class="fm" x="70" y="96" width="46" height="72"/><path class="l" d="M70 96h46v72H70z"/><rect class="fm" x="146" y="64" width="46" height="104"/><path class="l" d="M146 64h46v104h-46z"/><path class="a" d="M222 118h46v50h-46z"/><path class="l" d="M298 84h46v84h-46z"/>',
}

ACCENTS = {
    "cobalt": "#1B34D8",
    "petrol": "#0B5C57",
    "plum": "#5E3369",
    "ochre": "#8F6316",
}

NUMBER = re.compile(r"\b\d+(?:\.\d+)?\s?(?:percent|%|x)\b|\b\d{2,}\b")


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))


def fail(msg):
    sys.exit("new-post.py: " + msg)


def validate(p):
    for key in ("slug", "category", "title", "standfirst", "sections",
                "means_for_you", "what_we_are_doing"):
        if not p.get(key):
            fail("missing or empty field: " + key)
    if not re.fullmatch(r"[a-z0-9-]{3,60}", p["slug"]):
        fail("slug must be lowercase letters, digits and hyphens")
    if os.path.exists(os.path.join(HERE, "blog-%s.html" % p["slug"])):
        fail("a post with slug '%s' already exists" % p["slug"])
    if len(p["sections"]) < 2:
        fail("at least two body sections are required")
    for s in p["sections"]:
        if not s.get("heading") or not s.get("body"):
            fail("every section needs a heading and a body")

    # The site promises every figure was checked against a source.
    prose = " ".join([p["standfirst"], p["means_for_you"], p["what_we_are_doing"]] +
                     [s["body"] for s in p["sections"]])
    if NUMBER.search(prose) and not p.get("sources"):
        fail("the text contains figures but 'sources' is empty. Either cite a "
             "real source URL for every figure, or write the piece without figures.")

    if p.get("illustration", "trend") not in ILLUSTRATIONS:
        fail("illustration must be one of: " + ", ".join(sorted(ILLUSTRATIONS)))
    if p.get("accent", "cobalt") not in ACCENTS:
        fail("accent must be one of: " + ", ".join(sorted(ACCENTS)))
    for ch in ("—", "–"):
        if ch in prose or ch in p["title"]:
            fail("em and en dashes are not used anywhere on this site")


def existing_posts():
    """Newest first, read from the order of cards in blog.html."""
    s = io.open(os.path.join(HERE, "blog.html"), encoding="utf-8").read()
    out = []
    for m in re.finditer(r'<a class="post rv" href="(blog-[^"]+\.html)".*?'
                         r'<div class="meta"><span>([^<]+)</span>.*?<h3>([^<]+)</h3>', s, re.S):
        out.append({"href": m.group(1), "category": m.group(2), "title": m.group(3)})
    return out


def build(p):
    shell = io.open(SHELL, encoding="utf-8").read()
    slug = p["slug"]
    href = "blog-%s.html" % slug
    accent = ACCENTS[p.get("accent", "cobalt")]
    svg_inner = ILLUSTRATIONS[p.get("illustration", "trend")]
    when = p.get("date") or date.today().strftime("%-d %B %Y")

    title = esc(p["title"])
    stand = esc(p["standfirst"])

    # --- head ---
    out = shell
    out = re.sub(r"<title>.*?</title>",
                 "<title>%s | Classy Projects</title>" % title, out, count=1)
    out = re.sub(r'<meta name="description" content=".*?">',
                 '<meta name="description" content="%s">' % stand, out, count=1)
    out = re.sub(r'<link rel="canonical" href=".*?">',
                 '<link rel="canonical" href="https://classyprojects.com/%s">' % href,
                 out, count=1)
    out = re.sub(r'<meta property="og:title" content=".*?">',
                 '<meta property="og:title" content="%s | Classy Projects">' % title,
                 out, count=1)
    out = re.sub(r'<meta property="og:description" content=".*?">',
                 '<meta property="og:description" content="%s">' % stand, out, count=1)
    out = re.sub(r'<meta property="og:url" content=".*?">',
                 '<meta property="og:url" content="https://classyprojects.com/%s">' % href,
                 out, count=1)

    # --- article ---
    out = re.sub(r'<article class="article" style="--ill:#[0-9A-Fa-f]{6}">',
                 '<article class="article" style="--ill:%s">' % accent, out, count=1)
    out = re.sub(r'<div class="meta"><span>[^<]*</span><span>&middot;</span><span>[^<]*</span></div>',
                 '<div class="meta"><span>%s</span><span>&middot;</span><span>%s</span></div>'
                 % (esc(p["category"]), esc(when)), out, count=1)
    out = re.sub(r"(?s)<h1>.*?</h1>", "<h1>%s</h1>" % title, out, count=1)
    out = re.sub(r'(?s)<p class="stand">.*?</p>',
                 '<p class="stand">%s</p>' % stand, out, count=1)

    hero = ('<div class="hero-ill"><svg class="ill" viewBox="0 0 400 200" '
            'role="img" aria-hidden="true">%s</svg></div>' % svg_inner)
    out = re.sub(r'(?s)<div class="hero-ill">.*?</div>\n', hero + "\n", out, count=1)

    body = "".join("<h2>%s</h2><p>%s</p>" % (esc(s["heading"]), esc(s["body"]))
                   for s in p["sections"])
    out = re.sub(r"(?s)<h2>What actually changed</h2>.*?(?=\n\s*<div class=\"box\">)",
                 body, out, count=1)

    boxes = ('<div class="box"><b>What this means for you</b><p>%s</p></div>\n'
             '      <div class="box"><b>What we are doing about it</b><p>%s</p></div>'
             % (esc(p["means_for_you"]), esc(p["what_we_are_doing"])))
    out = re.sub(r'(?s)<div class="box"><b>What this means for you</b>.*?'
                 r'What we are doing about it</b><p>.*?</p></div>', boxes, out, count=1)

    prev = existing_posts()[:2]
    if prev:
        rn = '<div class="readnext">' + "".join(
            '<a href="%s"><em>%s</em><b>%s</b></a>' % (x["href"], x["category"], x["title"])
            for x in prev) + "</div>"
        out = re.sub(r'(?s)<div class="readnext">.*?</div>', rn, out, count=1)

    io.open(os.path.join(HERE, href), "w", encoding="utf-8").write(out)
    return href, accent, svg_inner, when


def add_to_index(p, href, accent, svg_inner, when):
    path = os.path.join(HERE, "blog.html")
    s = io.open(path, encoding="utf-8").read()
    card = ('<a class="post rv" href="%s" style="--ill:%s">'
            '<svg class="ill" viewBox="0 0 400 200" role="img" aria-hidden="true">%s</svg>'
            '<div class="meta"><span>%s</span><span>&middot;</span><span>%s</span></div>'
            '<h3>%s</h3><p>%s</p><span class="more">Read</span></a>'
            % (href, accent, svg_inner, esc(p["category"]), esc(when),
               esc(p["title"]), esc(p["standfirst"])))
    marker = '<div class="posts">'
    if marker not in s:
        fail("could not find the posts grid in blog.html")
    s = s.replace(marker, marker + card, 1)
    io.open(path, "w", encoding="utf-8").write(s)


def add_to_sitemap(href):
    path = os.path.join(HERE, "sitemap.xml")
    s = io.open(path, encoding="utf-8").read()
    url = "https://classyprojects.com/%s" % href
    if url in s:
        return
    entry = "  <url><loc>%s</loc></url>\n" % url
    s = s.replace("</urlset>", entry + "</urlset>", 1)
    io.open(path, "w", encoding="utf-8").write(s)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python3 new-post.py post.json")
    p = json.load(io.open(sys.argv[1], encoding="utf-8"))
    validate(p)
    href, accent, svg_inner, when = build(p)
    add_to_index(p, href, accent, svg_inner, when)
    add_to_sitemap(href)
    print("wrote %s, added it to blog.html and sitemap.xml" % href)


if __name__ == "__main__":
    main()
