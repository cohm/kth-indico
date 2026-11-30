"""Add Umami analytics to the published copy of the site (run by the Pages workflow).

Usage: python3 add-umami.py <site-dir>
UMAMI_SRC is the public Umami host's tracker script; UMAMI_ID is the website ID created for
this site in Umami. Leave UMAMI_ID empty to publish without analytics.

- Every deck (slides/*/index.html containing Reveal.initialize) gets the tracker plus a
  "slide" event on each slide change, with the h.v indices and the slide's heading.
- slides/index.html (the landing page) gets the tracker only.
- data-exclude-hash keeps reveal's #/3/1 addresses from counting as separate pageviews.

The source files in the repository never contain the tag, so local viewing is not tracked.
"""
import sys
from pathlib import Path

UMAMI_SRC = "https://app.particle.kth.se/t.js"
UMAMI_ID = "71e02829-087d-4e20-b76e-a7742faad7a7"

site = Path(sys.argv[1])
if not UMAMI_ID:
    print("add-umami: UMAMI_ID is empty; no tracking added")
    sys.exit(0)

tag = f'<script defer src="{UMAMI_SRC}" data-website-id="{UMAMI_ID}" data-exclude-hash="true"></script>'
slides = """<script>
  Reveal.on('slidechanged', (e) => {
    const h = e.currentSlide.querySelector('h1, h2');
    window.umami?.track('slide', {
      slide: `${e.indexh}.${e.indexv}`,
      title: h ? h.textContent.trim().slice(0, 80) : '',
    });
  });
</script>"""


def insert(path, block):
    page = path.read_text()
    if page.count("</body>") != 1:
        sys.exit(f"add-umami: {path} must have exactly one </body>")
    path.write_text(page.replace("</body>", block + "\n</body>"))


n = 0
for deck in sorted(site.glob("slides/*/index.html")):
    if "Reveal.initialize" in deck.read_text():
        insert(deck, tag + "\n" + slides)
        n += 1
insert(site / "slides/index.html", tag)
print(f"add-umami: {n} decks and the landing page tagged")
