"""Check handbook provenance, revised content, navigation, and project-site links."""
from collections import Counter
from difflib import SequenceMatcher
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urljoin, urlsplit


ROOT = Path(__file__).resolve().parent.parent
HANDBOOK = ROOT / "handbook"
CHAPTERS = HANDBOOK / "chapters"
SOURCE_SHA256 = "22d3cbccca79a71a2d16c42bad4e9de38777dd71c5e1bda6000032d269d51490"
PREFIX = "/Scouting-Advancement/"
UNCHANGED_SOURCE_PAGES = {34}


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
        self.chapter_links = []
        self.section_links = []
        self.home_links = []
        self.site_links = []
        self.in_site_nav = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "nav" and "app-nav" in attrs.get("class", "").split():
            self.in_site_nav = True
        if "id" in attrs:
            self.ids.append(attrs["id"])
            if re.fullmatch(r"page-\d+", attrs["id"]):
                self.page = int(attrs["id"][5:])
                self.pages[self.page] = []
        if tag in {"a", "img", "link", "script"}:
            key = "href" if tag in {"a", "link"} else "src"
            if key in attrs:
                self.links.append(attrs[key])
        if tag == "a":
            if self.in_site_nav:
                self.site_links.append(attrs)
            classes = attrs.get("class", "").split()
            if "chapter-link" in classes:
                self.chapter_links.append(attrs)
            if "section-link" in classes:
                self.section_links.append(attrs)
            if "home-link" in classes:
                self.home_links.append(attrs)
        if re.fullmatch(r"h[1-6]", tag):
            self.heading_counts[tag] += 1
        self.tables += tag == "table"
        self.image_count += tag == "img"

    def handle_endtag(self, tag):
        if tag == "nav":
            self.in_site_nav = False

    def handle_data(self, data):
        if self.page is not None:
            self.pages[self.page].append(data)

    def handle_comment(self, data):
        if data.strip() == "chapter-end":
            self.page = None


def compact(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def check_links(path, links, documents):
    base = "https://example.test" + PREFIX + path.relative_to(ROOT).as_posix()
    for link in links:
        parts = urlsplit(link)
        if parts.scheme or parts.netloc:
            continue
        resolved = urlsplit(urljoin(base, link))
        assert resolved.path.startswith(PREFIX), f"{path}: escapes project prefix: {link}"
        target = ROOT / unquote(resolved.path[len(PREFIX):])
        if target.is_dir():
            target /= "index.html"
        assert target.is_file(), f"{path}: missing target: {link}"
        if resolved.fragment and target in documents:
            assert unquote(resolved.fragment) in documents[target].ids, (
                f"{path}: missing anchor: {link}"
            )


def check():
    pdf = HANDBOOK / "source" / "bolton-troop-1-handbook-2013.pdf"
    assert sha256(pdf.read_bytes()).hexdigest() == SOURCE_SHA256, "PDF copy changed"
    source = (HANDBOOK / "source" / "extracted-layout.txt").read_text(
        encoding="utf-8"
    ).split("\f")
    assert len(source) == 45 and not source[-1].strip(), "Expected 44 source pages"

    markdown_files = sorted(CHAPTERS.glob("*.md"))
    assert len(markdown_files) == 12, "Expected eleven chapters and the parent survey"
    contents = (HANDBOOK / "README.md").read_text(encoding="utf-8")
    toc_entries = re.findall(
        r"(?m)^( +)- \[[^\]]+\]\(chapters/([^#]+)\.md#([^)]+)\)",
        contents,
    )
    expected_sections = Counter(f"{name}.html#{anchor}" for _, name, anchor in toc_entries)
    html_files = [HANDBOOK / "index.html"] + [
        path.with_suffix(".html") for path in markdown_files
    ]
    assert set(CHAPTERS.glob("*.html")) == set(html_files[1:]), "Unexpected HTML pages"
    documents = {}
    pages = {}
    for path in html_files:
        document = Document()
        document.feed(path.read_text(encoding="utf-8"))
        assert not [k for k, v in Counter(document.ids).items() if v > 1], (
            f"{path}: duplicate IDs"
        )
        assert document.heading_counts["h1"] == 1, f"{path}: expected one h1"
        assert len(document.chapter_links) == 12, f"{path}: incomplete chapter navigation"
        actual_sections = Counter(
            link["href"].removeprefix("chapters/") for link in document.section_links
        )
        assert actual_sections == expected_sections, f"{path}: section navigation differs from contents"
        assert len(document.home_links) == 1, f"{path}: missing contents navigation"
        current = [link for link in document.chapter_links + document.home_links if link.get("aria-current") == "page"]
        assert len(current) == 1, f"{path}: expected one current-page navigation link"
        if path == html_files[0]:
            assert current[0] in document.home_links, f"{path}: wrong current page"
        else:
            assert current[0].get("href") == path.name, f"{path}: wrong current chapter"
        assert not set(document.pages) & set(pages), f"{path}: duplicate source page"
        pages.update(document.pages)
        documents[path] = document
    assert documents[html_files[0]].image_count == 0, "Historical patch must not appear on the cover"
    council = documents[CHAPTERS / "03-troop-organization.html"]
    assert "local-council-heart-of-new-england-council" in council.ids
    assert "local-council-nashua-valley-council" in council.ids, "Historical anchor compatibility lost"
    for path in html_files:
        visible = " ".join("".join(part) for part in documents[path].pages.values())
        for former in ("Nashua Valley Council", "Massasoit District", "Grand Monadnock Lodge"):
            assert former not in visible, f"{path}: former affiliation still visible: {former}"
    assert "Mount Monadnock" in "".join(
        "".join(part) for part in documents[CHAPTERS / "02-troop-activities.html"].pages.values()
    ), "Geographical reference removed"
    assert sum(doc.tables for doc in documents.values()) == 1, "Survey contact table missing"
    assert set(pages) == {1, *range(5, 45)}, "Source page markers missing"

    for number in range(5, 42):
        lines = source[number - 1].splitlines()
        while lines and not lines[-1].strip():
            lines.pop()
        assert lines.pop().strip() == str(number), f"Source footer page {number}"
        original = "\n".join(lines)
        original = re.sub(r"(?m)^\s*o ", "", original)
        original = re.sub(
            r"(?m)^(\s*)\d+\.\s+(?!Introduction|Troop|Expectations|Scout|Bottles|Parental)",
            r"\1",
            original,
        )
        actual = "".join(pages[number])
        actual = re.sub(rf"Source PDF page {number}\.", "", actual)
        if number in UNCHANGED_SOURCE_PAGES:
            assert compact(original) == compact(actual), f"Unexpected change on page {number}"
        else:
            # Revised pages may differ substantially; overlap catches wholesale loss, not factual errors.
            original_words = re.findall(r"[a-z0-9]+", original.lower())
            actual_words = re.findall(r"[a-z0-9]+", actual.lower())
            overlap = SequenceMatcher(None, original_words, actual_words, autojunk=False).ratio()
            assert overlap >= 0.30, f"Insufficient source overlap on revised page {number}: {overlap:.2f}"
    print("PASS: unchanged source pages match; revised body pages retain source context.")

    survey_md = (CHAPTERS / "12-parent-interest-survey.md").read_text(encoding="utf-8")
    survey = documents[CHAPTERS / "12-parent-interest-survey.html"]
    survey_text = " ".join("".join(part) for part in survey.pages.values())
    for text in (survey_md, survey_text):
        for phrase in ("Preferred email", "Phone", "favorite hobbies and activities", "favorite sports",
                       "Campouts (attend)", "Troop Committee membership", "First aid", "Outdoor cooking",
                       "Merit badges or counseling interests", "Additional interests", "Print this page",
                       "this site does not collect or submit personal information", "separate application"):
            assert phrase in text, f"Printable survey missing: {phrase}"
        for phrase in ("Phone (days)", "Phone (nights)", "Cell Phone", "Home E-mail address",
                       "Work E-mail address", "American Business", "American Indian Culture"):
            assert phrase not in text, f"Obsolete survey field or badge list remains: {phrase}"
    assert "| Address |" not in survey_md, "Postal address should not be requested"
    assert "https://www.scouting.org/skills/merit-badges/all/" in survey.links
    print("PASS: printable survey retains volunteering and interests with simplified fields.")

    required = {
        "01-introduction": ["Scouting America", "seven ranks", "As an American", "First Parish of Bolton is Troop 1's chartered organization", "Tuesdays during the school year from 7:00 to 8:30 PM in Davis Hall", "Scouts learn from the example set by their adult leaders"],
        "02-troop-activities": ["two registered adult leaders age 21", "liquid fuels must not be used to start fires", "Summit Bechtel Reserve", "outdoor trips once a month during the school year", "two one-week summer camp opportunities each year: Treasure Valley and Camp Wanocksett", "Adults staying overnight at a Scouts BSA activity must have qualifying adult registration", "Catamount Lodge in Heart of New England Council", "have completed ILST", "ages 13 through 17 on the first day", "Parts A, B, and C", "unit leader recommendation", "primary fundraising activity is collecting and redeeming bottles and cans", "2013 handbook described most trip fees", "Current trip fees, subsidies, payment arrangements, and refunds remain to be confirmed"],
        "03-troop-organization": ["Quinapoxet District, Heart of New England Council", "Scout Life", "First Parish of Bolton is Troop 1's chartered organization"],
        "04-expectations-of-the-scouts": ["assistant patrol leader is not", "alternative does not apply to Eagle", "Scouts develop their duty to God", "ILST helps Scouts understand their troop leadership roles", "national prerequisite for Scouts BSA members attending NYLT"],
        "05-troop-meetings": ["Scouts should also bring their Scouts BSA Handbook", "each Tuesday during the school year from 7 PM to 8:30 PM in Davis Hall", "cancelled if schools are closed for a holiday or due to inclement weather", "visitors interested in learning more about the troop", "the Scouts clean up the area"],
        "06-troop-committee": ["Safeguarding Youth training", "annually", "The Committee meets on the first Sunday of each month at 7:00 PM in Davis Hall at First Parish of Bolton", "Confirm the current chair selection and agenda and minutes distribution"],
        "07-scout-advancement": ["Scout rank does not require one", "not a retest", "review their progress"],
        "08-troop-administration": ["more than 72 hours", "prohibits youth drivers", "4.2.1.2", "whose Scout needs assistance with activity fees or required gear", "All inquiries are kept in strict confidence", "Current trip fees, payment arrangements, subsidies, and refunds remain to be confirmed", "registered female adult leader"],
        "09-troop-policies-and-procedures": ["Scout spirit is not measured by counting attendance", "two-year youth age-gap rule"],
        "10-bottles-and-cans": ["two registered adult leaders age 21", "primary fundraising activity"],
        "11-parental-involvement": ["qualifying adult registration", "separate application"],
        "12-parent-interest-survey": ["Merit badges or counseling interests", "official merit badge catalog"],
    }
    for name, phrases in required.items():
        document = documents[CHAPTERS / f"{name}.html"]
        text = " ".join("".join(part) for part in document.pages.values())
        for phrase in phrases:
            assert phrase in text, f"{name}: revised content missing: {phrase}"
    committee = (CHAPTERS / "06-troop-committee.md").read_text(encoding="utf-8")
    assert "The Committee meets on the first Sunday of each month at 7:00 PM in Davis Hall" in committee
    assert "The Committee meets the last Sunday" not in committee
    uniform_phrases = {
        "05-troop-meetings": [
            "The 2013 handbook also described the following uniform details, which need confirmation",
            "Neckerchief slide",
        ],
        "09-troop-policies-and-procedures": [
            "Scout Shirt and the Troop's grey/red neckerchief",
            "acceptable alternative to the neckerchief at Troop meetings for Scouts who have attained the rank of Star",
            "Scout pants, belt and socks are encouraged but are not required",
            "Neat, clean blue jeans may be worn instead of Scout pants to meetings",
            "Class A uniforms must be worn to all meetings",
            "any event in which the Troop is seen by the general public",
            "Troop's gray t-shirt or another t-shirt from an approved Scouting event",
            "whenever the planned event involves strenuous physical activity",
            "One Class B t-shirt is provided by the Troop to each Scout",
            "This historical sash guidance needs troop confirmation",
            "Confirm current sash guidance with troop leaders",
            "must not reject a candidate solely for uniforming or require purchasing clothing",
        ],
    }
    for name, phrases in uniform_phrases.items():
        markdown = (CHAPTERS / f"{name}.md").read_text(encoding="utf-8")
        rendered = " ".join("".join(part) for part in documents[CHAPTERS / f"{name}.html"].pages.values())
        for phrase in phrases:
            assert phrase in markdown and phrase in rendered, f"{name}: uniform guidance missing: {phrase}"
    sorting = CHAPTERS / "10-bottles-and-cans.md"
    sorting_markdown = sorting.read_text(encoding="utf-8")
    sorting_html = " ".join("".join(part) for part in documents[sorting.with_suffix(".html")].pages.values())
    for text in (sorting_markdown, sorting_html):
        for phrase in (
            "Two or three Scouts coordinate as a sorting team",
            "usually on Saturday afternoon",
            "find a replacement in advance",
            "communicated in advance to the Bottles and Cans Coordinator",
            "Work as a team until the sorting and cleanup are complete",
            "Sorting on Sunday or after public hours requires permission",
            "Confirm current access and permission with the town and troop coordinator",
            "non-latex option",
            "handle broken glass safely",
            "Take an inventory of the shed supplies",
            "confirm the current rule with the town",
            "The 2013 handbook described hauling typically on Saturdays",
        ):
            assert phrase in text, f"Sorting guidance missing: {phrase}"
        for phrase in ("25 empty boxes", "Collect beer case boxes", "Good sources for these boxes",
                       "Firewater", "Country Cupboard", "Colonial Spirits", "Bacon's Wine",
                       "case boxes you brought", "You remembered to bring boxes"):
            assert phrase not in text, f"Removed box procurement still present: {phrase}"
    for path in CHAPTERS.glob("*.md"):
        text = path.read_text(encoding="utf-8").lower()
        assert "sole source of funds" not in text and "bolton fair" not in text, path
        document = documents[path.with_suffix(".html")]
        rendered = " ".join("".join(part) for part in document.pages.values()).lower()
        assert "sole source of funds" not in rendered and "bolton fair" not in rendered, path
    contact_url = "https://www.troopwebhost.org/Troop1Bolton/Index.htm"
    for name in ("01-introduction", "02-troop-activities", "08-troop-administration",
                 "09-troop-policies-and-procedures", "10-bottles-and-cans"):
        assert contact_url in documents[CHAPTERS / f"{name}.html"].links, f"{name}: missing contact link"
    for path in html_files:
        assert "Revision in progress" in path.read_text(encoding="utf-8"), f"{path}: missing draft notice"
    print("PASS: key policy and editorial updates and draft notices appear in generated pages.")

    for path, document in documents.items():
        check_links(path, document.links, documents)
    landing = documents[html_files[0]]
    for index, path in enumerate(html_files[1:]):
        relative = "chapters/" + path.name
        assert any(link.startswith(relative + "#") for link in landing.links), (
            f"Missing contents link to {path.name}"
        )
        links = documents[path].links
        assert "../index.html" in links, f"Missing contents navigation in {path.name}"
        if index:
            assert html_files[index].name in links, f"Missing previous link in {path.name}"
        if index + 2 < len(html_files):
            assert html_files[index + 2].name in links, f"Missing next link in {path.name}"
    assert 'href="handbook/"' in (ROOT / "index.html").read_text(encoding="utf-8")

    site_pages = [
        (ROOT / "index.html", ""),
        (ROOT / "boards-of-review" / "index.html", "boards-of-review/"),
        (ROOT / "advancement" / "index.html", "advancement/"),
    ] + [(path, "handbook/") for path in html_files]
    expected_routes = [PREFIX, PREFIX + "handbook/", PREFIX + "boards-of-review/", PREFIX + "advancement/"]
    for path, current_route in site_pages:
        doc = documents.get(path) or Document()
        if path not in documents:
            doc.feed(path.read_text(encoding="utf-8"))
        base = "https://example.test" + PREFIX + path.relative_to(ROOT).as_posix()
        routes = [urlsplit(urljoin(base, link["href"])).path.removesuffix("index.html") for link in doc.site_links]
        assert routes == expected_routes, f"{path}: site navigation routes differ"
        current = [link for link in doc.site_links if link.get("aria-current") == "page"]
        assert len(current) == 1 and routes[doc.site_links.index(current[0])] == PREFIX + current_route, (
            f"{path}: incorrect current site section"
        )
        assert any(urlsplit(urljoin(base, link)).path == PREFIX + "assets/site.css" for link in doc.links), (
            f"{path}: shared stylesheet missing"
        )
        check_links(path, [link["href"] for link in doc.site_links], documents)

    # Validate links in the Markdown source as well as in the generated site.
    markdown_paths = [HANDBOOK / "README.md"] + markdown_files
    markdown_docs = {}
    for path in markdown_paths:
        text = path.read_text(encoding="utf-8")
        document = Document()
        document.ids = re.findall(r'<a id="([^"]+)"></a>', text)
        markdown_docs[path] = document
    for path in markdown_paths:
        text = path.read_text(encoding="utf-8")
        links = re.findall(r"\]\(([^)]+)\)", text)
        check_links(path, links, markdown_docs)
    print("PASS: chapter contents, previous/next navigation, and HTML/Markdown links.")
    print("PASS: shared site navigation and stylesheet on every page.")
    print("PASS: PDF checksum, heading structure, survey tables, and cover.")


if __name__ == "__main__":
    check()
