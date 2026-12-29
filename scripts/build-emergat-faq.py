"""Render the Emergat FAQ in all site languages from a trusted Orbidocs checkout."""

import argparse
import re
from pathlib import Path

import markdown
import yaml
from bs4 import BeautifulSoup, Comment


SITE = Path("dist")
ORIGIN = "https://emergat.org"
HOMES = {"en": "/", "pl": "/pl/", "cs": "/cs/"}
BACK = {"en": "Home", "pl": "Strona główna", "cs": "Úvodní stránka"}
SOURCES = Path("doc/ops/faq")
ASSETS = ("emergat-faq.css", "emergat-faq.js")
LOCAL_PATH = re.compile(
    rb"file:/|(?<![\w./-])/(?:Users|Volumes|home|mnt|tmp|private/(?:tmp|var))/"
)


def check_article(faq: BeautifulSoup) -> None:
    if len(faq.select("h1")) != 1 or not faq.h1.get_text(strip=True):
        raise ValueError("Expected one FAQ title")
    if [q.get("id") for q in faq.select("h3")] != [f"p{i:02}" for i in range(1, 21)]:
        raise ValueError("Expected questions p01 through p20 in order")
    ids = set()
    for tag in faq.select("[id]"):
        if tag["id"] in ids:
            raise ValueError(f"Duplicate FAQ anchor: {tag['id']}")
        ids.add(tag["id"])
    for link in faq.select("a[href]"):
        href = link["href"]
        if href.startswith("#") and href[1:] in ids:
            continue
        if not href.startswith("https://"):
            raise ValueError(f"Review this FAQ link before republishing: {href}")

    check_ballot(faq)


def check_ballot(faq: BeautifulSoup) -> None:
    """Keep the no-script result consistent with the translated voting controls."""
    demo = faq.select_one("h3#p13 ~ .emergat-vote")
    labels = ("passed", "no-quorum", "no-majority", "not-unanimous", "early", "late")
    if (
        not demo
        or not all(demo.get("data-" + key) for key in labels)
        or not demo.select_one(":scope > button[hidden]")
    ):
        raise ValueError("Incomplete voting example in question 13")
    ballots = demo.select(":scope > .ballots[hidden] select")
    if len(ballots) != 3:
        raise ValueError("Expected three ballots")
    for ballot, default in zip(ballots, ("yes", "yes", "absent")):
        choices = [o.get("value") for o in ballot.select("option")]
        selected = [o.get("value") for o in ballot.select("option[selected]")]
        if choices != ["yes", "no", "abstain", "absent"] or selected != [default]:
            raise ValueError("Incorrect ballot choices or initial votes")
    for key, fields in (("early", ["present", "yes"]), ("late", ["yes"])):
        if sorted(re.findall(r"{([^{}]*)}", demo["data-" + key])) != fields:
            raise ValueError(f"Incorrect tally placeholders in data-{key}")
    results = demo.select(".results > div")
    if len(results) != 2:
        raise ValueError("Expected two results")
    for panel, status, message, template in (
        (results[0], "true", "data-passed", "data-early"),
        (results[1], "false", "data-not-unanimous", "data-late"),
    ):
        tally = demo[template].replace("{present}", "2").replace("{yes}", "2")
        if (
            panel.get("data-accepted") != status
            or not panel.strong or panel.strong.get_text(strip=True) != demo[message]
            or not panel.span or panel.span.get_text(strip=True) != tally
        ):
            raise ValueError("Static results disagree with the ballot messages")


def render(orbidocs: Path, lang: str, home: str) -> bytes:
    source = SOURCES / f"emergat-faq.{lang}.md"
    text = (orbidocs / source).read_text(encoding="utf-8")
    header, separator, body = text[4:].partition("\n---\n")
    if not text.startswith("---\n") or not separator:
        raise ValueError("Missing Orbidocs FAQ front matter")
    metadata = yaml.safe_load(header)
    if not isinstance(metadata, dict) or metadata.get("lang") != lang:
        raise ValueError(f"Expected lang: {lang} in {source}")
    description = metadata.get("description")
    if not isinstance(description, str) or not description.strip():
        raise ValueError("Expected a description in the FAQ front matter")

    # Keep explicit anchor IDs and the raw HTML figures and voting controls.
    fragment = markdown.markdown(body, extensions=["attr_list", "toc"])
    faq = BeautifulSoup(
        f'<div class="emergat-faq" lang="{lang}">{fragment}</div>', "html.parser"
    )
    check_article(faq)

    # Keep each home page's language names, current selection and layout.
    shell = SITE / home.lstrip("/") / "index.html"
    page = BeautifulSoup(shell.read_text(encoding="utf-8"), "html.parser")
    if page.html.get("lang") != lang or not page.select_one(
        f'nav a[hreflang="{lang}"][aria-current="page"]'
    ):
        raise ValueError(f"Expected {lang} as the current language in {shell}")
    if not page.select_one(f'article a[href="{home}faq/"]'):
        raise ValueError(f"Missing link to {home}faq/ in {shell}")
    page.title.string = faq.h1.get_text(strip=True) + " · Emergat"
    page.select_one("meta[name=description]")["content"] = description
    page.select_one("link[rel=canonical]")["href"] = ORIGIN + home + "faq/"
    for selector, prefix, destinations in (
        ("nav a[hreflang]", "", HOMES),
        ("link[rel=alternate]", ORIGIN, {**HOMES, "x-default": HOMES["en"]}),
    ):
        links = page.select(selector)
        if sorted(link.get("hreflang", "") for link in links) != sorted(destinations):
            raise ValueError(f"Unexpected language links for {selector} in {shell}")
        for link in links:
            link["href"] = prefix + destinations[link["hreflang"]] + "faq/"
    back = page.new_tag("a", href=home)
    back.string = "← " + BACK[lang]
    page.nav.wrap(page.new_tag("div", attrs={"class": "faq-nav"}))
    page.nav.insert_before(back)
    brand = page.header.h1
    brand.name = "a"
    brand["href"] = home
    page.article.clear()
    page.article.append(faq.div)
    page.head.append(page.new_tag("link", rel="stylesheet", href="/faq/emergat-faq.css"))
    page.head.append("\n")
    page.head.append(page.new_tag("script", src="/faq/emergat-faq.js", defer=""))
    page.head.append("\n")
    page.html.insert_before(Comment(f" Generated by make faq from orbidocs/{source}. "))
    page.html.insert_before("\n")
    return str(page).encode("utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("orbidocs", type=Path)
    parser.add_argument(
        "--check", action="store_true", help="Report stale files without writing"
    )
    args = parser.parse_args()

    # Read all inputs before replacing any file. Keep checkout paths out of HTML.
    try:
        files = {
            SITE / "faq" / name: (args.orbidocs / "styles" / name).read_bytes()
            for name in ASSETS
        }
        for lang, home in HOMES.items():
            target = SITE / home.lstrip("/") / "faq/index.html"
            files[target] = render(args.orbidocs, lang, home)
        for name, data in files.items():
            if not data.strip():
                raise ValueError(f"Empty {name}")
            if LOCAL_PATH.search(data):
                raise ValueError(f"Possible local filesystem path in {name}")
    except FileNotFoundError as error:
        raise SystemExit(
            f"Missing {error.filename}. Check ORBIDOCS and the home pages."
        ) from error
    except (ValueError, yaml.YAMLError) as error:
        raise SystemExit(f"Invalid FAQ: {error}") from error

    stale = []
    for target, data in files.items():
        if target.is_file() and target.read_bytes() == data:
            continue
        if args.check:
            stale.append(str(target))
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            print(f"Wrote {target}")
    if stale:
        raise SystemExit("Run make faq to refresh " + ", ".join(stale))


if __name__ == "__main__":
    main()
