"""Export the isolated signature lab from the reviewed, loopback Wagtail fixture."""
import argparse
from html import escape
from pathlib import Path
from shutil import copy2
from urllib.parse import urljoin
from urllib.request import urlopen

from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
STATIC = HERE.parents[1] / "home/static"
PUBLIC = "https://www.aasthaskincentre.in/"
ARTICLE = "/treatments/acne-scar-treatment/"
PLATES = {
    "acne": ("skin-hand", "Silt"),
    "pigment": ("skin-daylight", "Ochre"),
    "hair": ("comb-study", "Wine"),
    "medical": ("skin-texture", "Moss"),
    "laser": ("cotton-detail", "Ink"),
    "aesthetic": ("notebook-study", "Rose"),
}
CHAPTERS = ("what-are-acne-scars", "guide-11", "which-acne-scar-treatments-may-be-considered")


def get(origin, path):
    with urlopen(urljoin(origin, path), timeout=25) as response:
        return BeautifulSoup(response.read(), "html.parser")


def url(path):
    return escape(urljoin(PUBLIC, path), quote=True)


def discovery(origin, output):
    home = get(origin, "/")
    index, plates = [], []
    for number, panel in enumerate(home.select("[data-atlas-panel]"), 1):
        key = panel["data-atlas-panel"]
        photo, theme = PLATES[key]
        filename = f"{photo}-guide-640.webp"
        copy2(STATIC / "images/studio-v4-renditions" / filename, output / "media" / filename)
        label = escape(panel.select_one("h3").get_text(" ", strip=True))
        text = escape(panel.select_one(".v4-atlas-reading p").get_text(" ", strip=True))
        index.append(f'<a id="index-{key}" data-index href="#plate-{key}"><span>{number:02}</span>{label}</a>')
        links = "".join(
            f'<li><a href="{url(link["href"])}">{escape(link.get_text(" ", strip=True))}<span aria-hidden="true">↗</span></a></li>'
            for link in panel.select(".v4-atlas-reading nav a")
        )
        loading = 'fetchpriority="high"' if number == 1 else 'loading="lazy"'
        plates.append(f'''<section id="plate-{key}" class="plate" data-plate data-theme="{theme.lower()}">
  <figure class="plate-art">
    <div class="plate-window"><img src="media/{filename}" {loading} decoding="async" width="640" height="640" alt=""></div>
    <figcaption>Editorial photograph</figcaption>
    <span class="plate-number" aria-hidden="true">{number:02}</span>
  </figure>
  <div class="plate-reading">
    <p class="proof-label">Specialty {number:02} / {len(PLATES):02}</p>
    <h2>{label}</h2>
    <p class="plate-lede">{text}</p>
    <nav aria-label="{label} published guides"><ul>{links}</ul></nav>
  </div>
</section>''')
    assert len(plates) == len(PLATES)
    return (HERE / "discovery.html").read_text(encoding="utf-8").replace("<!-- INDEX -->", "\n".join(index)).replace("<!-- PLATES -->", "\n".join(plates))


def folio(origin):
    article = get(origin, ARTICLE).select_one(".st-prose")
    sections = []
    for number, anchor in enumerate(CHAPTERS, 1):
        heading = article.find("h2", id=anchor)
        paragraph = heading.find_next("p")
        label = escape(heading.get_text(" ", strip=True))
        excerpt = escape(paragraph.get_text(" ", strip=True))
        items = ""
        if excerpt.endswith(":"):
            published_list = paragraph.find_next_sibling()
            if published_list and published_list.name == "ul":
                items = "<ul>" + "".join(
                    f"<li>{escape(item.get_text(' ', strip=True))}</li>"
                    for item in published_list.find_all("li", recursive=False)
                ) + "</ul>"
        sections.append(f'''<section class="folio-chapter">
  <span class="chapter-index" aria-hidden="true">{number:02}</span>
  <div><h3>{label}</h3><p>{excerpt}</p>{items}<a href="{url(ARTICLE + '#' + anchor)}">Read this section <span aria-hidden="true">↗</span></a></div>
</section>''')
    return (HERE / "folio.html").read_text(encoding="utf-8").replace("<!-- CHAPTERS -->", "\n".join(sections))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--origin", default="http://127.0.0.1:8047")
    args = parser.parse_args()
    output = args.output
    (output / "media").mkdir(parents=True, exist_ok=True)
    for file in ("lab.css", "discovery.js", "folio.js", "paper.js"):
        copy2(HERE / file, output / file)
    copy2(STATIC / "fonts/bricolage-grotesque-latin-variable.ttf", output / "media")
    copy2(STATIC / "fonts/bricolage-grotesque-OFL.txt", output / "media")
    for name, document in (("discovery", discovery(args.origin, output)), ("folio", folio(args.origin))):
        (output / f"{name}.html").write_text(document, encoding="utf-8")


if __name__ == "__main__":
    main()
