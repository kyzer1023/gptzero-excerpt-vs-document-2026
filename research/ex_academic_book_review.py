"""Extract English scholarly book review bodies from their public HTML."""
import re

from bs4 import BeautifulSoup

HOSTS = {"www.h-net.org"}

_HNET_END = re.compile(
    r"^(?:(?:notes?|endnotes?|footnotes?|references|bibliography|works cited)"
    r"\s*[:.]?$|\[\d+\]\.?\s+|copyright\b|©|citation:|"
    r"if there is additional discussion of this review\b)",
    re.IGNORECASE,
)
_BRACKET_NOTE = re.compile(r"\[\d+\]")


def _paragraph_text(paragraph):
    for marker in paragraph.select("sup"):
        if re.fullmatch(r"\s*\[?\d+\]?\s*", marker.get_text()):
            marker.decompose()
    for line_break in paragraph.find_all("br"):
        line_break.replace_with("\n")
    return paragraph.get_text().strip()


def _hnet_body(soup):
    paragraphs = soup.select("div.text p.revtext")
    byline = next(
        (p for p in paragraphs if p.strong and p.strong.get_text(strip=True) == "Reviewed by"),
        None,
    )
    if byline is None:
        raise ValueError("H-Net reviewer byline missing")
    title = ""
    body = []
    for paragraph in byline.find_next_siblings():
        if paragraph.name == "div" and paragraph.select_one('a[href^="showpdf.php"]'):
            break
        if paragraph.name != "p":
            continue
        classes = paragraph.get("class", [])
        if not body and "center" in classes:
            title = " ".join(paragraph.get_text().split())
        if "revtext" not in classes:
            continue
        text = _paragraph_text(paragraph)
        if _HNET_END.match(text):
            break
        if not body and " ".join(text.split()) == title:
            continue
        text = _BRACKET_NOTE.sub("", text).strip()
        if text:
            body.append(text)
    return body


def extract(html: bytes, row: dict) -> str:
    soup = BeautifulSoup(html, "html.parser")
    body = _hnet_body(soup)
    text = "\n\n".join(body)
    if not 800 <= len(text.split()) <= 1500:
        raise ValueError("Review body outside 800–1500 words")
    return text
