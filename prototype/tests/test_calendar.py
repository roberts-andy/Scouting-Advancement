"""Focused browser checks. Run against the local or hosted prototype with Chrome."""

import os
from pathlib import Path
import unittest

from playwright.sync_api import sync_playwright, expect


BASE_URL = os.environ.get("PROTOTYPE_URL", "http://127.0.0.1:8873/")
SCREENSHOTS = os.environ.get("PROTOTYPE_SCREENSHOTS")


class AdventureCalendarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def setUp(self):
        self.context = self.browser.new_context(
            viewport={"width": 1440, "height": 1000}, reduced_motion="reduce"
        )
        self.page = self.context.new_page()
        self.errors = []
        self.failures = []
        self.requests = []
        self.write_requests = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.on(
            "console",
            lambda message: self.errors.append(message.text)
            if message.type == "error"
            else None,
        )
        self.page.on(
            "response",
            lambda response: self.failures.append(f"{response.status} {response.url}")
            if response.status >= 400
            else None,
        )
        self.page.on("request", lambda request: self.requests.append(request.url))
        self.page.on(
            "request",
            lambda request: self.write_requests.append(f"{request.method} {request.url}")
            if request.method not in {"GET", "HEAD"}
            else None,
        )
        self.page.goto(BASE_URL, wait_until="networkidle")
        expect(self.page.locator("#home-title")).to_be_visible()

    def tearDown(self):
        self.context.close()
        self.assertEqual(self.errors, [], "Browser console/runtime errors")
        self.assertEqual(self.failures, [], "HTTP resource errors")
        self.assertEqual(self.write_requests, [], "The public prototype must never submit RSVP or other writes")

    def capture(self, name):
        if SCREENSHOTS:
            target = Path(SCREENSHOTS)
            target.mkdir(parents=True, exist_ok=True)
            self.page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
            self.page.screenshot(path=str(target / name), full_page=True)

    def assert_no_overflow(self):
        self.assertTrue(
            self.page.evaluate(
                "document.documentElement.scrollWidth <= window.innerWidth"
            ),
            "Page should not scroll horizontally",
        )

    def test_public_payload_photography_and_responsive_home(self):
        self.assertFalse(any("member-demo.json" in url for url in self.requests))
        self.assertTrue(all(url.startswith(BASE_URL) for url in self.requests))
        self.assertTrue(
            self.page.locator("main img").evaluate_all(
                "images => images.every(image => image.complete && image.naturalWidth > 0)"
            )
        )
        self.assert_no_overflow()
        self.capture("adventures-desktop.png")
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.assert_no_overflow()
        expect(self.page.get_by_role("button", name="Menu")).to_be_visible()
        self.capture("adventures-mobile.png")
        self.page.set_viewport_size({"width": 320, "height": 720})
        self.assert_no_overflow()

    def test_filters_and_trip_detail(self):
        expect(self.page.locator("#outings .outing")).to_have_count(2)
        self.page.get_by_role("button", name="Winter", exact=True).click()
        expect(self.page.locator("#outings .outing")).to_have_count(1)
        expect(self.page.get_by_role("button", name="Winter", exact=True)).to_have_attribute("aria-pressed", "true")
        self.page.locator("#outings .outing").click()
        expect(self.page.get_by_role("heading", level=1)).to_have_text("Klondike Derby")
        expect(self.page.get_by_role("heading", level=1)).to_be_focused()
        expect(self.page.locator(".detail-meta")).to_contain_text("January 29, 2027")
        expect(self.page.locator(".detail-meta")).to_contain_text("January 13, 2027")
        expect(self.page.locator(".editorial-disclosure")).to_contain_text("not a confirmed itinerary")
        self.page.get_by_role("link", name="Next adventures", exact=True).last.click()
        self.page.get_by_role("button", name="Service", exact=True).click()
        expect(self.page.locator("#outings .outing")).to_have_count(1)
        expect(self.page.locator("#outings")).to_contain_text("Wreaths Across America")
        self.page.get_by_role("button", name="Meetings", exact=True).click()
        expect(self.page.locator("#outings")).to_contain_text("Troop Meeting")

    def test_calendar_month_list_filters_and_empty_state(self):
        self.page.get_by_role("link", name="Calendar", exact=True).click()
        expect(self.page.locator("#month-title")).to_have_text("December 2026")
        expect(self.page.locator(".calendar-event")).to_have_count(3)
        expect(self.page.locator(".calendar-day.today")).to_contain_text("16")
        self.page.get_by_role("button", name="Next month").click()
        expect(self.page.locator("#month-title")).to_have_text("January 2027")
        expect(self.page.locator(".calendar-deadline")).to_contain_text("Klondike")
        self.page.get_by_role("button", name="List", exact=True).click()
        expect(self.page.locator(".list-row")).to_have_count(2)
        expect(self.page.locator(".deadline-row")).to_contain_text("Jan 13")
        expect(self.page.locator(".list-row").last).to_contain_text("Sign-up deadline: January 13, 2027")
        self.page.get_by_role("button", name="Service", exact=True).click()
        expect(self.page.locator(".empty-state")).to_be_visible()
        self.page.get_by_role("button", name="Reset to sample season").click()
        expect(self.page.locator("#month-title")).to_have_text("December 2026")
        expect(self.page.locator(".list-row")).to_have_count(3)
        self.page.get_by_role("button", name="Previous month").click()
        expect(self.page.locator("#month-title")).to_have_text("November 2026")
        expect(self.page.locator(".list-row")).to_contain_text("Wachusett")
        self.page.get_by_role("button", name="Sample today").click()
        self.page.get_by_role("button", name="Month", exact=True).click()
        self.capture("calendar-desktop.png")
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.assert_no_overflow()
        self.capture("calendar-mobile.png")

    def test_synthetic_member_state_is_separate_and_ephemeral(self):
        self.page.get_by_role("link", name="Get to know the adventure").click()
        expect(self.page.locator(".prep-panel")).to_have_count(0)
        self.page.get_by_role("button", name="Member demo").click()
        expect(self.page.locator("#member-notice")).to_be_visible()
        expect(self.page.locator(".prep-panel")).to_contain_text("SYNTHETIC MEMBER DEMO")
        self.assertTrue(any("member-demo.json" in url for url in self.requests))
        self.page.locator("#rsvp").select_option("Planning to go")
        expect(self.page.locator("#prep-status")).to_contain_text("Nothing submitted")
        self.page.locator("[data-check]").first.check()
        expect(self.page.locator("#prep-status")).to_contain_text("1 of 3")
        self.capture("member-detail-desktop.png")
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.assert_no_overflow()
        self.capture("member-detail-mobile.png")
        self.page.get_by_role("button", name="Public view", exact=True).click()
        expect(self.page.locator(".prep-panel")).to_have_count(0)
        expect(self.page.locator("#member-notice")).to_be_hidden()
        self.page.reload(wait_until="networkidle")
        expect(self.page.locator(".prep-panel")).to_have_count(0)
        self.page.get_by_role("button", name="Member demo").click()
        expect(self.page.locator("#rsvp")).to_have_value("Not decided")
        expect(self.page.locator("[data-check]").first).not_to_be_checked()

    def test_archive_gallery_and_keyboard_dismissal(self):
        self.page.get_by_role("link", name="The good stuff", exact=True).click()
        expect(self.page.locator(".archive-list .list-row")).to_have_count(4)
        self.page.locator(".story-card").first.click()
        expect(self.page.get_by_role("heading", level=1)).to_have_text("Nantucket Camp and Bike")
        expect(self.page.locator(".detail-story")).to_contain_text("ferry")
        expect(self.page.locator(".editorial-disclosure")).to_contain_text("Not a verified recap")
        gallery = self.page.locator(".gallery-link")
        gallery.click()
        expect(self.page.locator("dialog")).to_be_visible()
        expect(self.page.locator("dialog img")).to_have_attribute("src", "assets/coast.jpg")
        self.page.keyboard.press("Escape")
        expect(self.page.locator("dialog")).to_have_count(0)
        expect(gallery).to_be_focused()

    def test_mobile_navigation_and_unknown_route(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.reload(wait_until="networkidle")
        menu = self.page.get_by_role("button", name="Menu")
        menu.click()
        expect(menu).to_have_attribute("aria-expanded", "true")
        self.page.keyboard.press("Escape")
        expect(menu).to_be_focused()
        expect(menu).to_have_attribute("aria-expanded", "false")
        menu.click()
        self.page.get_by_role("link", name="Calendar", exact=True).click()
        expect(menu).to_have_attribute("aria-expanded", "false")
        expect(self.page.get_by_role("heading", level=1)).to_be_focused()
        expect(self.page.get_by_role("button", name="List", exact=True)).to_have_attribute("aria-pressed", "true")
        expect(self.page.locator(".list-row")).to_have_count(3)
        self.page.goto(BASE_URL + "#trip/%")
        expect(self.page.get_by_role("heading", level=1)).to_have_text("That trail is not here.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
