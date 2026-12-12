"""Check the published survey independently of the older TeX manuscript."""

from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
import re

from pypdf import PdfReader


class PaperPage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.values = defaultdict(list)
        self.edition = []
        self.in_edition = False

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "p":
            classes = (fields.get("class") or "").split()
            self.in_edition = bool({"hero-editor-note", "edition"}.intersection(classes))
        if tag == "meta":
            if fields.get("name") and fields.get("content"):
                self.values[fields["name"]].append(fields["content"].strip())

    def handle_endtag(self, tag):
        if tag == "p":
            self.in_edition = False

    def handle_data(self, data):
        if self.in_edition:
            self.edition.append(data)


def check_release(docs: Path) -> None:
    paper = PdfReader(docs / "paper.pdf")
    metadata = paper.metadata
    if not metadata or not metadata.title or not metadata.author:
        raise ValueError("The PDF needs title and author metadata")

    tags = PaperPage()
    tags.feed((docs / "survey.html").read_text(encoding="utf-8"))
    home = PaperPage()
    home.feed((docs / "index.html").read_text(encoding="utf-8"))
    if tags.values["citation_title"] != [metadata.title.strip()]:
        raise ValueError("PDF title disagrees with survey.html")
    authors = [name.strip() for name in metadata.author.split(",")]
    if tags.values["citation_author"] != authors:
        raise ValueError("PDF author order disagrees with survey.html")

    pages = len(paper.pages)
    for name, page in (("survey.html", tags), ("index.html", home)):
        counts = re.findall(r"\b(\d+)\s+pages\b", "".join(page.edition))
        if set(counts) != {str(pages)}:
            raise ValueError(f"{name} must show the PDF length of {pages} pages, got {counts}")
    print(f"Verified {metadata.title} ({len(authors)} authors, {pages} pages)")


if __name__ == "__main__":
    check_release(Path(__file__).resolve().parents[1] / "docs")
