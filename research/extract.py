#!/usr/bin/env python3
"""Recreate the verified corpus texts from the public source pages."""

import argparse
import csv
import hashlib
import time
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]
HOSTS = {"api.parliament.uk", "journals.openedition.org",
         "www.nobelprize.org", "web.archive.org"}


def allowed(url):
    parsed = urlsplit(url)
    return parsed.scheme == "https" and parsed.netloc in HOSTS


class SourceRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed(newurl):
            raise ValueError("Redirect left the public source hosts.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def visible(node):
    for tag in node.select("br"):
        tag.replace_with("\n")
    for tag in node.select("p, li, blockquote, h1, h2, h3, h4, h5, h6"):
        tag.insert_before("\n")
        tag.insert_after("\n")
    return node.get_text().strip()


def join_blocks(nodes):
    return "\n\n".join(visible(node) for node in nodes if node.get_text(strip=True))


def extract_html(html, row):
    soup = BeautifulSoup(html, "html.parser")
    domain = row["domain"]
    url = row["url"]
    if domain == "hansard_congressional":
        anchor = soup.find("a", attrs={"name": urlsplit(url).fragment})
        if anchor is None:
            raise ValueError("Contribution anchor is missing.")
        block = anchor.parent.select_one("blockquote.contribution_text")
        for tag in block.select("a.column-permalink"):
            tag.decompose()
        return join_blocks(block.find_all("p", recursive=False))

    if domain == "univ_press_criticism":
        body = soup.select_one("#text > .wResizable")
        for tag in body.select(".paranumber, .sidenotes, .footnotecall, .footnote, "
                               ".notes, .encadre, .image, figure, .linkanchor"):
            tag.decompose()
        return visible(body)

    if domain == "lecture_catalogue":
        article = soup.select_one("article.page-content")
        nodes = article.find_all(["p", "blockquote", "h3", "h4", "ul", "ol", "hr"],
                                 recursive=False)
        start, stop = map(int, row["body_slice"].split(":"))
        nodes = [node for node in nodes[start:stop] if node.name != "hr"]
        for node in nodes:
            for tag in node.select('sup a[href^="#"]'):
                tag.decompose()
        return join_blocks(nodes)

    if domain == "control":
        cell = soup.select_one('td.a12[width="372"]')
        units = cell.find_all(["p", "table"], recursive=False)
        stop = next(index for index, node in enumerate(units)
                    if "Cautionary Note Regarding Forward-Looking Statements" in node.get_text())
        blocks = []
        for node in units[:stop + 1]:
            for tag in node.select("br"):
                tag.replace_with("\n")
            blocks.append(node.get_text("\n", strip=True) if node.name == "table" else visible(node))
        return "\n\n".join(block for block in blocks if block)

    raise ValueError("Unsupported corpus domain.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=ROOT / "research" / "corpus_candidates.csv")
    parser.add_argument("--texts-dir", type=Path, default=ROOT / "research" / "texts")
    args = parser.parse_args()
    opener = build_opener(SourceRedirects())
    texts = {}
    with args.csv.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            source = row["source_id"]
            url = row["url"]
            if not allowed(url) or not source or source in (".", "..") or Path(source).name != source:
                parser.exit(1, "Invalid source path or URL in corpus CSV.\n")
            dest = args.texts_dir / f"{source}.txt"
            if dest.is_file() and row.get("text_sha256"):
                payload = dest.read_bytes()
                if hashlib.sha256(payload).hexdigest() == row["text_sha256"] and len(payload.decode("utf-8").split()) == int(row["est_word_count"]):
                    texts[dest] = payload
                    continue
            last_error = None
            html = None
            for attempt in range(1, 9):
                try:
                    request = Request(url, headers={"User-Agent": "curl"})
                    with opener.open(request, timeout=60) as response:
                        html = response.read()
                    break
                except OSError as error:
                    last_error = error
                    time.sleep(min(2 * attempt, 10))
            if html is None:
                parser.exit(1, f"{source}: source fetch or extraction failed ({type(last_error).__name__}).\n")
            try:
                body = extract_html(html, row)
            except (AttributeError, OSError, StopIteration, ValueError) as error:
                parser.exit(1, f"{source}: source fetch or extraction failed ({type(error).__name__}).\n")
            payload = body.encode("utf-8")
            if (len(body.split()) != int(row["est_word_count"])
                    or hashlib.sha256(payload).hexdigest() != row["text_sha256"]):
                parser.exit(1, f"{source}: extracted text differs from the verified corpus.\n")
            path = args.texts_dir / f"{source}.txt"
            if path.exists() and path.read_bytes() != payload:
                parser.exit(1, f"{source}: existing text differs from the verified corpus.\n")
            texts[path] = payload
    args.texts_dir.mkdir(parents=True, exist_ok=True)
    for path, payload in texts.items():
        if not path.exists():
            with path.open("xb") as handle:
                handle.write(payload)
    print(f"Verified {len(texts)} corpus texts in {args.texts_dir}.")


if __name__ == "__main__":
    main()
