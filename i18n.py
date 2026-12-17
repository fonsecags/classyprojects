#!/usr/bin/env python3
"""
Build the Spanish and Portuguese editions of the core pages.

    python3 i18n.py es
    python3 i18n.py pt
    python3 i18n.py all

Reads the English page, applies lang/<code>.json (a flat map of English
source string to translation, applied longest first), then rewrites the
machinery around it: html lang, canonical and og URLs, hreflang alternates,
the language switcher, and every internal link.

Pages that exist only in English (the blog and the case studies) are linked
with a ../ prefix from inside a translated directory, so a reader following
one lands on the English page rather than a 404.

Anything left untranslated is reported at the end. The build does not fail on
it, because some strings (brand names, Renault, GA4) are meant to stay.
"""

import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://classyprojects.com"

CORE = ["index.html", "services.html", "advertising.html", "ai.html",
        "software.html", "growth.html", "work.html", "about.html",
        "contact.html"]

LANGS = {
    "es": {"code": "es", "label": "Español", "dir": "es"},
    "pt": {"code": "pt-BR", "label": "Português", "dir": "pt"},
}

# Strings that are correct as they stand in every language.
KEEP = {
    "Classy Projects", "Renault", "Dacia", "Nissan", "Subaru", "Rememore",
    "Memorial Hospitals Group", "Back to the Future", "Ghostbusters",
    "James Bond", "Batman", "Star Trek", "Marvel", "DC", "Octopus Menu",
    "Gineko Cokan", "HC Marbella International Hospital",
    "Real Madrid Foundation", "Disney", "HBO", "WWE", "La Tertulia Café",
    "PencilStep", "GA4", "Google", "Meta", "Microsoft",
    "Reddit", "LinkedIn", "TikTok", "YouTube", "Merchant Center",
    "Performance Max", "Demand Gen", "Shopping", "Stripe", "Pfizer",
    "MailOnline", "Lloyds Banking Group", "Online Marketing Solutions Ltd",
    "hello@classyprojects.com", "you@company.com", "London", "Málaga",
}


def load(lang):
    path = os.path.join(HERE, "lang", "%s.json" % lang)
    if not os.path.exists(path):
        sys.exit("i18n.py: missing dictionary %s" % path)
    d = json.load(io.open(path, encoding="utf-8"))
    # longest first, so "What we do" never eats the inside of a longer phrase
    return sorted(d.items(), key=lambda kv: -len(kv[0]))


def switcher(current, page):
    """EN / ES / PT links. A translated page links to its sibling."""
    out = []
    for code, href in (("EN", "../%s" % page if current != "en" else page),
                       ("ES", "es/%s" % page if current == "en" else
                        ("%s" % page if current == "es" else "../es/%s" % page)),
                       ("PT", "pt/%s" % page if current == "en" else
                        ("%s" % page if current == "pt" else "../pt/%s" % page))):
        cur = (code.lower() == current) or (code == "EN" and current == "en")
        out.append('<a href="%s"%s>%s</a>' % (href, ' aria-current="true"' if cur else "", code))
    return '<span class="lang">%s</span>' % "".join(out)


def alternates(page):
    return ('<link rel="alternate" hreflang="en" href="%s/%s">'
            '<link rel="alternate" hreflang="es" href="%s/es/%s">'
            '<link rel="alternate" hreflang="pt-BR" href="%s/pt/%s">'
            '<link rel="alternate" hreflang="x-default" href="%s/%s">'
            % (BASE, page, BASE, page, BASE, page, BASE, page))


LANG_CSS = """
.lang{display:inline-flex;border:1px solid var(--line)}
.lang a{font-family:var(--display);font-size:.78rem;font-weight:600;letter-spacing:.02em;
  color:var(--dim);padding:.42rem .5rem;transition:.2s}
.lang a+a{border-left:1px solid var(--line)}
.lang a:hover{color:var(--fg)}
.lang a[aria-current]{color:var(--fg);background:var(--panel)}
@media (max-width:520px){.lang a{padding:.42rem .38rem;font-size:.74rem}}
"""


def relink(html, page):
    """Inside a translated directory, English only pages need ../."""
    def fix(m):
        href = m.group(1)
        if href in CORE or href.startswith(("http", "mailto:", "#", "../")):
            return m.group(0)
        if href.endswith(".html") or href in ("robots.txt", "sitemap.xml"):
            return 'href="../%s"' % href
        return m.group(0)
    html = re.sub(r'href="([^"]+)"', fix, html)

    def fixsrc(m):
        src = m.group(1)
        if src.startswith(("http", "data:", "../", "/")):
            return m.group(0)
        return 'src="../%s"' % src
    return re.sub(r'src="([^"]+)"', fixsrc, html)


def build(lang, page, pairs):
    meta = LANGS[lang]
    src = io.open(os.path.join(HERE, page), encoding="utf-8").read()
    # Strip any switcher already on the English page, otherwise the translated
    # copy inherits it and ends up with two.
    src = re.sub(r'(?s)<span class="lang">.*?</span>\s*', "", src)
    src = src.replace(LANG_CSS, "")
    out = src

    # Protect names that must survive translation. "Menu" must never turn
    # "Octopus Menu" into "Octopus Menú", so brand strings become sentinels
    # first, the dictionary runs, then the sentinels come back.
    # Protect a name only when no dictionary phrase contains it. "Octopus Menu"
    # is protected so the bare "Menu" entry cannot touch it; "London" is not,
    # because "Based in London," is itself a phrase we translate.
    keys = [k for k, _ in pairs]
    guard = sorted([k for k in KEEP if not any(k in key for key in keys)],
                   key=len, reverse=True)
    for i, k in enumerate(guard):
        out = out.replace(k, "\x00%d\x00" % i)

    # Whole word matching. Without it "Work" turns "Working software" into
    # "Trabajosing software". A key still cannot protect a longer phrase that
    # merely starts with it, so long phrases must be in the dictionary too.
    for en, tr in pairs:
        if en[:1].isalnum() and en[-1:].isalnum():
            out = re.sub(r"(?<![0-9A-Za-z])%s(?![0-9A-Za-z])" % re.escape(en),
                         lambda m, t=tr: t, out)
        else:
            out = out.replace(en, tr)

    for i, k in enumerate(guard):
        out = out.replace("\x00%d\x00" % i, k)

    out = relink(out, page)

    # canonical and og point at the translated URL
    url = "%s/%s/%s" % (BASE, meta["dir"], page)
    out = re.sub(r'<link rel="canonical" href="[^"]*">',
                 '<link rel="canonical" href="%s">' % url, out, count=1)
    out = re.sub(r'<meta property="og:url" content="[^"]*">',
                 '<meta property="og:url" content="%s">' % url, out, count=1)
    out = re.sub(r'<meta property="og:locale" content="[^"]*">', "", out)
    out = out.replace('<meta property="og:type" content="website">',
                      '<meta property="og:type" content="website">\n'
                      '<meta property="og:locale" content="%s">' % meta["code"].replace("-", "_"),
                      1)

    # hreflang, injected once after the canonical
    out = re.sub(r'(<link rel="canonical" href="[^"]*">)',
                 r"\1\n" + alternates(page), out, count=1)

    # language attribute, and the switcher into the nav
    out = out.replace('<meta charset="utf-8">',
                      '<meta charset="utf-8">\n<meta name="cp-lang" content="%s">' % meta["code"], 1)
    out = out.replace("</style>", LANG_CSS + "</style>", 1)
    out = out.replace('<button class="burger"',
                      switcher(lang, page) + '\n      <button class="burger"', 1)

    dest_dir = os.path.join(HERE, meta["dir"])
    if not os.path.isdir(dest_dir):
        os.makedirs(dest_dir)
    io.open(os.path.join(dest_dir, page), "w", encoding="utf-8").write(out)
    return out


def add_switcher_to_english():
    """The English pages need the switcher too, and their own hreflang."""
    for page in CORE:
        path = os.path.join(HERE, page)
        s = io.open(path, encoding="utf-8").read()
        if 'class="lang"' in s:
            continue
        s = s.replace("</style>", LANG_CSS + "</style>", 1)
        s = s.replace('<button class="burger"',
                      switcher("en", page) + '\n      <button class="burger"', 1)
        s = re.sub(r'(<link rel="canonical" href="[^"]*">)',
                   r"\1\n" + alternates(page), s, count=1)
        io.open(path, "w", encoding="utf-8").write(s)


def visible(html):
    t = re.sub(r'(?s)<style.*?</style>|<script.*?</script>|<svg.*?</svg>', "", html)
    t = re.sub(r"(?s)<[^>]+>", "\n", t)
    return [x.strip() for x in t.split("\n") if x.strip()]


def leftovers(html, page):
    """Lines that survived translation unchanged from the English page."""
    english = set(visible(io.open(os.path.join(HERE, page), encoding="utf-8").read()))
    out = []
    for line in visible(html):
        if line in english and len(line) > 3 and line not in KEEP and not line.replace('.','').isdigit():
            out.append(line)
    return out


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    langs = ["es", "pt"] if which == "all" else [which]
    add_switcher_to_english()
    for lang in langs:
        pairs = load(lang)
        misses = 0
        for page in CORE:
            html = build(lang, page, pairs)
            left = leftovers(html, page)
            if left:
                misses += len(left)
                print("  %s/%s: %d untranslated line(s)" % (lang, page, len(left)))
                for line in left[:4]:
                    print("      %s" % line[:96])
        print("%s: built %d pages, %d untranslated lines" % (lang, len(CORE), misses))


if __name__ == "__main__":
    main()
