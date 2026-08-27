# Weekly blog routine

A scheduled cloud agent runs once a week, checks what actually changed on the
advertising and search platforms, and publishes at most one article. It pushes
straight to `main`, and Netlify redeploys. Nobody reviews it before it goes live,
so the rules below are not style preferences. They are the conditions under which
publishing unreviewed is acceptable at all.

## The one rule that matters

**Never publish a figure you have not read at its original source.**

Every article on this site ends with "I check these against the original source
before publishing, and I do not quote a number I have not read myself." One
invented statistic breaks that promise on every article at once.

So: open the source, read the number, record the URL. If you cannot open the
source, write the piece without the figure. `new-post.py` refuses to build a page
that contains numbers with an empty `sources` list, but it cannot tell whether a
number is true. That part is on you.

## Publishing nothing is a valid week

Most weeks nothing genuinely changes. An article published because it was
Monday is filler, and filler is what makes a blog look automated.

Publish only if you can answer yes to all three:

1. Something concrete changed in the last two weeks, at a named platform
2. It changes what a business should actually do, not just what it should know
3. No existing article already covers it

Otherwise, stop and change nothing. Do not lower the bar to fill the slot.

## Voice

Read three existing articles before writing. Match them.

- Plain English. Short sentences. No jargon that a competent business owner
  would have to look up
- No dashes of any kind. No em dash, no en dash, no double hyphen. The generator
  rejects them
- Business outcomes, not traffic metrics. What it costs, what it earns, what it
  breaks
- Never "revolutionary", "game changing", "in today's fast paced landscape",
  or any sentence that could open any article about anything
- Do not claim client results. This site deliberately publishes none

## Structure

Three body sections, roughly 60 to 110 words each:

1. What actually changed. The concrete fact, with its source
2. Why it matters more than it looks. The second order effect
3. The part most people miss. The thing a careful practitioner would notice

Then two boxes, which the generator adds:

- **What this means for you.** Written to the reader's business
- **What we are doing about it.** What the practice is actually changing. If
  there is no honest answer, say what you are watching and why

## How to publish

Write a JSON brief and run the generator:

    python3 new-post.py post.json

Fields:

    slug              lowercase, hyphens, no "blog-" prefix, must be new
    category          Search, Paid search, Paid media, Budgets, Retail,
                      Measurement, AI, Local or Reporting
    title             sentence case, no trailing full stop
    standfirst        one or two sentences, also used as the meta description
    date              e.g. "27 August 2026"
    illustration      search, trend, panels, grid, pipe, flow, place or bars
    accent            cobalt, petrol, plum or ochre
    sections          [{heading, body}, ...], at least two
    means_for_you     the first box
    what_we_are_doing the second box
    sources           ["https://...", ...] every URL you actually opened

The generator writes the page, adds a card to `blog.html`, adds the URL to
`sitemap.xml` and points the article at the two most recent posts. It clones the
shared page shell from an existing article, so nav, styles and footer stay
current automatically.

Then commit and push to `main`. Netlify does the rest.

## Where to look

Google Ads release notes, Google Search Central blog, Google Merchant Center
release notes, Microsoft Advertising blog, Meta for Business news, GA4 release
notes. Prefer the platform's own announcement over anyone's commentary on it.
