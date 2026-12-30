"""Extract English policy prose from Carnegie Endowment's archived posts."""
import json
import re
from datetime import datetime
from urllib.parse import urlsplit

from bs4 import BeautifulSoup, Comment, Tag

HOSTS = {"carnegieendowment.org"}

_CREDIT = re.compile(
    r"^(?:Source\s*:|(?:This (?:article|piece|commentary|essay|op-ed|publication|post)|"
    r"A version of this (?:article|piece|commentary|essay|op-ed|post))\s+"
    r"(?:originally (?:appeared|ran)|(?:was |is )(?:first |originally )?(?:published|posted)|"
    r"first appeared|appeared originally|is republished)\b)",
    re.I,
)
_SECTIONS = {"p", "h2", "h3", "h4", "h5", "h6"}
_INLINE = {"a", "b", "cite", "em", "i", "s", "small", "span", "strong", "sub", "sup", "u"}
_PARAGRAPH_BREAK = re.compile(r"(?:\s*\x00){2,}\s*")
_LINE_BREAK = re.compile(r"\s*\x00\s*")


def metadata(soup, url):
    if soup.html is None or soup.html.get("lang") != "en":
        raise ValueError("Missing English page language")
    for script in soup.select('script[type="application/ld+json"]'):
        article = json.loads(script.get_text())
        if article.get("@type") == "Article" and article.get("url") == urlsplit(url).path:
            break
    else:
        raise ValueError("Missing matching Article metadata")

    names = [author["name"].strip() for author in article.get("author", [])
             if author.get("@type") == "Person" and author.get("name")]
    if not names or len(names) != len(article["author"]):
        raise ValueError("Missing named person byline")
    date = article["datePublished"]
    published = datetime.strptime(date, "%b %d, %Y")
    visible = soup.find("span", string=date)
    if visible is None or "Published on" not in visible.parent.get_text(" ", strip=True):
        raise ValueError("Missing visible publication date")
    title = soup.select_one("main h2.text-headlineH2Phone")
    if title is None:
        raise ValueError("Missing article headline")
    return title.get_text().strip(), names, date, published.year


def _body_blocks(container):
    inline = []
    for node in container.children:
        if isinstance(node, Comment):
            continue
        if not isinstance(node, Tag):
            inline.append(str(node))
        elif node.name in _INLINE:
            inline.append(node.get_text())
        elif node.name in _SECTIONS or node.name == "div":
            if inline:
                yield "".join(inline)
                inline.clear()
            if node.name == "div":
                yield from _body_blocks(node)
            else:
                yield node.get_text()
        elif node.get_text().strip():
            raise ValueError(f"Unrecognized article body element: {node.name}")
    if inline:
        yield "".join(inline)


def body_text(soup):
    blocks = soup.select("main section .white-scheme > .cms-html.html-block")
    if len(blocks) != 1:
        raise ValueError("Expected one archived article body")
    block = blocks[0]
    for node in block.select("figure, figcaption, .contentImg, .photo-caption, "
                             "script, style, [role=doc-noteref], "
                             'sup:has(a[href^="#"]), a[href^="#_ftn"], a[href^="#fn"]'):
        node.decompose()

    if block.select_one("table, ol, ul, blockquote, dl, iframe"):
        raise ValueError("Contains table, list, block quotation, or embedded document")

    for line_break in block.find_all("br"):
        line_break.replace_with("\x00")
    paragraphs = []
    for section in _body_blocks(block):
        for part in _PARAGRAPH_BREAK.split(section):
            value = _LINE_BREAK.sub("\n", part).strip()
            if value and not _CREDIT.match(value):
                paragraphs.append(value)

    if not paragraphs:
        raise ValueError("Empty article body")
    return "\n\n".join(paragraphs)


def extract(html: bytes, row: dict) -> str:
    soup = BeautifulSoup(html, "html.parser")
    title, names, date, year = metadata(soup, row["url"])
    if (title != row["title"] or "; ".join(names) != row["author"]
            or str(year) != row["year"] or row["notes"].partition(" | ")[0] != date):
        raise ValueError("Article metadata differs from manifest")
    body = body_text(soup)
    if not 800 <= len(body.split()) <= 1500:
        raise ValueError("Article outside the 800–1,500 word range")
    return body
