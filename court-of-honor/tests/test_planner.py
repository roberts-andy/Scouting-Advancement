"""Browser checks for the court of honor planner."""

from pathlib import Path
from datetime import datetime, timezone
import unittest

from playwright.sync_api import expect, sync_playwright


PAGE = (Path(__file__).resolve().parents[1] / "index.html").as_uri()


class PlannerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def setUp(self):
        self.page = self.browser.new_page()
        self.page.goto(PAGE)

    def tearDown(self):
        self.page.close()

    def upload(self, contents):
        self.page.locator("#report").set_input_files({
            "name": "report.csv",
            "mimeType": "text/csv",
            "buffer": contents.encode("utf-8"),
        })
        self.page.get_by_role("button", name="Generate resources").click()

    def test_report_instructions_can_be_opened_and_closed(self):
        instructions = self.page.locator(".report-instructions")
        summary = self.page.get_by_text("How to download the recognition report")
        self.assertIsNone(instructions.get_attribute("open"))
        summary.focus()
        self.page.keyboard.press("Enter")
        expect(instructions).to_have_attribute("open", "")
        expect(instructions).to_contain_text("Include Not-Awarded Regardless of Date Range")
        expect(instructions).not_to_contain_text("Include Awarded Within Date Range")
        expect(instructions).to_contain_text("last court of honor")
        summary.click()
        self.assertIsNone(instructions.get_attribute("open"))

    def test_editable_defaults_use_current_local_date(self):
        context = self.browser.new_context(timezone_id="America/Los_Angeles")
        page = context.new_page()
        try:
            page.clock.set_fixed_time(datetime(2026, 1, 1, 2, 30, tzinfo=timezone.utc))
            page.goto(PAGE)
            expect(page.get_by_label("Unit name")).to_have_value("Troop 1 Bolton")
            expect(page.get_by_label("Location")).to_have_value("David Hall")
            expect(page.get_by_label("Ceremony date")).to_have_value("2025-12-31")
            page.get_by_label("Unit name").fill("Troop 2")
            page.get_by_label("Location").fill("Community Center")
            page.get_by_label("Ceremony date").fill("2026-02-01")
            page.locator("#report").set_input_files({
                "name": "report.csv",
                "mimeType": "text/csv",
                "buffer": b"Name,Type,Recognition\nAlex Example,Rank,Scout\n",
            })
            page.get_by_role("button", name="Generate resources").click()
            expect(page.locator("#script .subtitle")).to_have_text(
                "Troop 2 | February 1, 2026 | Community Center"
            )
        finally:
            context.close()

    def test_import_counts_quoted_fields_and_summary(self):
        self.upload(
            '\ufeffTroop Recognition Report\r\n\r\nYouths By Name\r\n\r\n'
            'Name,Type,Recognition,Date,\r\n'
            '"Scout, Alex",Merit Badge,"First Aid",01/01/2026,\r\n'
            '"Scout, Alex",Rank,Tenderfoot,01/01/2026,\r\n'
            '"Scout ""Sam""",Award,"Service, Honor",01/01/2026,\r\n'
            'Scout Taylor,Merit Badge,First Aid,01/01/2026,\r\n'
            '\r\nSummary\r\nType,Recognition,Count,\r\n'
            'Merit Badges,First Aid,99,\r\n'
        )
        expect(self.page.locator("#status")).to_contain_text("4 recognition entries")
        script = self.page.locator("#script")
        expect(script).to_contain_text("Scout, Alex: First Aid")
        expect(script).to_contain_text('Scout "Sam": Service, Honor (Award)')
        expect(script).to_contain_text("Tenderfoot")
        shopping = self.page.locator("#shopping")
        row = shopping.locator("tr").filter(has_text="First Aid")
        self.assertEqual(row.locator("td").all_text_contents(), ["First Aid", "2", "2"])
        expect(shopping).to_contain_text("Total: 4 recognition item(s); 4 card(s)")
        bags = shopping.get_by_role("link", name="Brown paper sandwich bags")
        expect(bags).to_have_attribute("href", "https://www.amazon.com/dp/B0CGZXW4Y2")
        expect(shopping).to_contain_text("3 needed (one per Scout name)")
        expect(self.page.locator("#warnings")).to_contain_text("Award")

    def test_errors_clear_stale_output_and_do_not_interpret_markup(self):
        self.upload('Name,Type,Recognition\n"<img src=x>",Rank,Scout\n')
        expect(self.page.locator("#script")).to_contain_text("<img src=x>")
        self.assertEqual(self.page.locator("#script img").count(), 0)
        self.upload('Name,Type,Recognition\nScout,Rank,"unclosed')
        expect(self.page.locator("#warnings")).to_contain_text("not closed")
        expect(self.page.locator("#results")).to_be_hidden()
        self.upload("Wrong,Header\nA,B\n")
        expect(self.page.locator("#warnings")).to_contain_text("Could not find")

    def test_duplicates_and_print_selection(self):
        self.upload("Name,Type,Recognition\nScout,Rank,Scout\nScout,Rank,Scout\n")
        expect(self.page.locator("#warnings")).to_contain_text("repeated")
        self.page.evaluate("window.print = () => {}")
        self.page.get_by_role("button", name="Print shopping list").click()
        self.page.emulate_media(media="print")
        expect(self.page.locator("#script")).to_be_hidden()
        expect(self.page.locator("#shopping")).to_be_visible()
        self.page.emulate_media(media="screen")
        self.page.get_by_role("button", name="Print script").click()
        self.page.emulate_media(media="print")
        expect(self.page.locator("#script")).to_be_visible()
        expect(self.page.locator("#shopping")).to_be_hidden()

    def test_setup_and_script_use_last_then_first_name_order(self):
        self.upload(
            'Name,Type,Recognition\n'
            'Alex Zebra,Merit Badge,First Aid\n'
            '"Adams, Zoe",Rank,Tenderfoot\n'
            'Brian Adams,Merit Badge,Camping\n'
            'Brian Adams,Rank,First Class\n'
            'Brian Adams,Rank,Second Class\n'
            'Dylan Zebra Jr.,Merit Badge,Swimming\n'
        )
        setup = self.page.locator("#setup")
        self.assertEqual(
            setup.locator("ol").last.locator("li").all_text_contents(),
            ["Brian Adams", "Adams, Zoe", "Alex Zebra", "Dylan Zebra Jr."],
        )
        self.assertEqual(
            self.page.locator("#script ul").first.locator("li").all_text_contents(),
            ["Brian Adams: Camping", "Alex Zebra: First Aid", "Dylan Zebra Jr.: Swimming"],
        )
        expect(setup).to_contain_text("all but the highest rank patch and all rank certificates")
        expect(setup).to_contain_text("place a safety pin in the rank patch")
        expect(self.page.locator("#shopping")).to_contain_text("4 needed (one per Scout name)")
        expect(self.page.locator("#shopping")).to_contain_text("Safety pins — 2 needed")
        self.page.evaluate("window.print = () => {}")
        self.page.get_by_role("button", name="Print setup instructions").click()
        self.page.emulate_media(media="print")
        expect(setup).to_be_visible()
        expect(self.page.locator("#script")).to_be_hidden()
        expect(self.page.locator("#shopping")).to_be_hidden()

    def test_optional_details_appear_in_printable_script(self):
        self.page.get_by_label("Special guests").fill("Guest One\nGuest Two")
        self.page.get_by_label("Invocation").fill("Led by <speaker>\nA moment of reflection")
        self.page.get_by_label("Announcements").fill("Summer camp registration")
        self.page.get_by_label("Scoutmaster minute").fill("Thoughts on service")
        self.upload("Name,Type,Recognition\nAlex Example,Rank,Scout\n")
        script = self.page.locator("#script")
        for heading, content in (
            ("Special guests", "Guest One\nGuest Two"),
            ("Invocation", "Led by <speaker>\nA moment of reflection"),
            ("Announcements", "Summer camp registration"),
            ("Scoutmaster minute", "Thoughts on service"),
        ):
            section = script.get_by_role("heading", name=heading, exact=True)
            paragraph = section.locator("xpath=following-sibling::p[1]")
            self.assertEqual(paragraph.text_content(), content)
            self.assertEqual(paragraph.evaluate("e => getComputedStyle(e).whiteSpace"), "pre-wrap")
        self.assertEqual(script.locator("speaker").count(), 0)
        self.page.evaluate("window.print = () => {}")
        self.page.get_by_role("button", name="Print script").click()
        self.page.emulate_media(media="print")
        expect(script).to_contain_text("Summer camp registration")
        expect(self.page.locator("#shopping")).to_be_hidden()

    def test_optional_fields_fill_their_columns(self):
        for width in (360, 1200):
            self.page.set_viewport_size({"width": width, "height": 900})
            for field in self.page.locator(".detail-fields textarea").all():
                dimensions = field.evaluate("""element => ({
                    box: element.getBoundingClientRect().width,
                    container: element.parentElement.getBoundingClientRect().width
                })""")
                self.assertAlmostEqual(dimensions["box"], dimensions["container"], delta=1)
            self.assertTrue(self.page.evaluate(
                "document.documentElement.scrollWidth <= window.innerWidth"
            ))


if __name__ == "__main__":
    unittest.main()
