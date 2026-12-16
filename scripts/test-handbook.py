"""Check transcription coverage, generated HTML, and project-site links locally."""
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urljoin, urlsplit


ROOT = Path(__file__).resolve().parent.parent
HANDBOOK = ROOT / "handbook"
SOURCE_SHA256 = "22d3cbccca79a71a2d16c42bad4e9de38777dd71c5e1bda6000032d269d51490"


class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.pages = {}
        self.page = None
        self.heading_counts = Counter()
        self.tables = 0
        self.image_count = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
            if re.fullmatch(r"page-\d+", attrs["id"]):
                self.page = int(attrs["id"][5:])
                self.pages[self.page] = []
        if tag in {"a", "img"}:
            key = "href" if tag == "a" else "src"
            if key in attrs:
                self.links.append(attrs[key])
        if re.fullmatch(r"h[1-6]", tag):
            self.heading_counts[tag] += 1
        self.tables += tag == "table"
        self.image_count += tag == "img"

    def handle_data(self, data):
        if self.page is not None:
            self.pages[self.page].append(data)


def compact(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def check():
    pdf = HANDBOOK / "source" / "bolton-troop-1-handbook-2013.pdf"
    assert sha256(pdf.read_bytes()).hexdigest() == SOURCE_SHA256, "PDF copy changed"
    source = (HANDBOOK / "source" / "extracted-layout.txt").read_text(
        encoding="utf-8"
    ).split("\f")
    assert len(source) == 45 and not source[-1].strip(), "Expected 44 source pages"
    document = Document()
    document.feed((HANDBOOK / "index.html").read_text(encoding="utf-8"))
    assert not [k for k, v in Counter(document.ids).items() if v > 1], "Duplicate IDs"
    assert document.heading_counts["h1"] == 1
    assert document.heading_counts["h2"] == 13, "Contents, eleven chapters, survey"
    assert document.tables == 3, "Personal fields and two merit badge tables"
    assert document.image_count == 1, "Cover photograph missing"

    for number in range(5, 42):
        lines = source[number - 1].splitlines()
        while lines and not lines[-1].strip():
            lines.pop()
        assert lines.pop().strip() == str(number), f"Source footer page {number}"
        original = "\n".join(lines)
        original = re.sub(r"(?m)^\s*o ", "", original)
        original = re.sub(r"(?m)^(\s*)\d+\.\s+(?!Introduction|Troop|Expectations|Scout|Bottles|Parental)", r"\1", original)
        actual = "".join(document.pages[number])
        actual = re.sub(rf"Source PDF page {number}\.", "", actual)
        assert compact(original) == compact(actual), f"Text differs on page {number}"
    print("PASS: source text preserved in order on all 37 body pages (5-41).")

    # Survey columns are intentionally reconstructed, so compare token coverage
    # instead of the layout extractor's interleaved column reading order.
    for number in range(42, 45):
        original = re.sub(rf"\n\s*{number}\s*$", "", source[number - 1])
        expected = Counter(re.findall(r"[a-z0-9]+", original.lower()))
        actual = Counter(re.findall(r"[a-z0-9]+", "".join(document.pages[number]).lower()))
        missing = expected - actual
        assert not missing, f"Survey page {number} missing words: {missing}"
    print("PASS: all survey words retained on pages 42-44; all 44 pages accounted for.")

    site_prefix = "/Scouting-Advancement/"
    for link in document.links:
        parts = urlsplit(link)
        if parts.scheme or parts.netloc:
            continue
        resolved = urlsplit(urljoin("https://example.test" + site_prefix + "handbook/", link))
        assert resolved.path.startswith(site_prefix), f"Escapes project prefix: {link}"
        relative = unquote(resolved.path[len(site_prefix):])
        path = ROOT / relative
        if path.is_dir():
            path /= "index.html"
        assert path.is_file(), f"Missing local target: {link}"
        if resolved.fragment and path == HANDBOOK / "index.html":
            assert unquote(resolved.fragment) in document.ids, f"Missing anchor: {link}"
    assert 'href="handbook/"' in (ROOT / "index.html").read_text(encoding="utf-8")
    print(f"PASS: {len(document.links)} link/image targets and all handbook anchors resolve.")
    print("PASS: original PDF checksum, heading structure, tables, and cover image.")


if __name__ == "__main__":
    check()
