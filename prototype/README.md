# Troop adventure calendar — public prototype

An independent front end. No existing site, handbook, or audit content is modified.
No framework, build step, registration, authentication, or operational integration.
Published with user authorization on the existing GitHub Pages site at
[/Scouting-Advancement/prototype/](https://roberts-andy.github.io/Scouting-Advancement/prototype/).
The member switch remains a public, synthetic demonstration—not a protected area.

## Launch locally

From this directory:

```powershell
python .\serve.py
```

Open <http://127.0.0.1:8873/>. Use `--port 8874` to choose another port.
A local HTTP server is required for JSON loading.
Do not open `index.html` directly. Stop the server with Ctrl+C.
All runtime files, including photographs, are local; no CDN or remote font is used.
The preview date is intentionally fixed at December 16, 2026.

## Try it

- Discover the Klondike feature, filter upcoming events, then open a trip.
- Switch to Calendar, move between December and January, and try Month/List.
- Open The good stuff, a story, and its enlarged illustrative photograph.
- Switch on Member demo and open a future event to try the synthetic RSVP and
  checklist. Switch back to Public view to hide them. Refresh clears changes.
- On mobile, use Menu. Navigation, filters, view switches, gallery, and form
  controls support keyboard input; Escape dismisses the gallery and mobile menu.

## Truth, privacy, and content

Public event examples (name/start date): Nantucket Camp and Bike (Oct 10, 2026);
Corn Maze Campout (Sept 18); Mount Wachusett Qualifying Hike (Nov 14);
Operation Elf (Dec 13); Wreaths Across America (Dec 19); Troop Meeting (Dec 22);
Klondike Derby (Jan 29, 2027; sign-up deadline Jan 13).
Source: [Troop 1 public homepage](https://www.troopwebhost.org/Troop1Bolton/Index.htm),
as supplied in the confirmed brief. Nantucket's ferry/cycling context was also
supplied. No authenticated gallery, private page, feed, or member record is used.

All descriptions are expressive **editorial drafts**, not verified itineraries or
trip recaps. No invented participant quotations, achievements, counts, prices,
availability, departure logistics, or attendance claims. Unknown facts are labeled.
No Scout/family names are included. Public photographer credits below identify
licensed image sources, not troop participants.

`data/events.json` is the public content boundary. `data/member-demo.json` is a
separate, explicitly synthetic payload requested only after selecting Member demo.
**Separation is not security.** Both files are publicly accessible on GitHub Pages
and on the local preview server. Never replace the demo JSON with real member information. The switch is
not an access-control mechanism; real member data requires a server-authorized API,
per-request permissions, private caching rules, and a privacy review.
No browser storage, analytics, credentials, cookies, or form submission is used.

## Image attribution

Downloaded, resized JPEGs under the [Unsplash License](https://unsplash.com/license).
These images illustrate atmosphere only: they are **not troop photographs**, nor
verified photographs of the named destinations or events. The license for these
third-party images is separate from the repository software license.

| Local asset | Photographer / source | Actual subject |
|---|---|---|
| `assets/winter.jpg` | [Himmel S / Unsplash](https://unsplash.com/photos/u-CRlCZwpzI) | Winter forest, Finland |
| `assets/coast.jpg` | [Patrick Hendry / Unsplash](https://unsplash.com/photos/EUXL1bKCgrY) | Coastal bicycles |
| `assets/mountain.jpg` | [Praswin Prakashan / Unsplash](https://unsplash.com/photos/R7-Whgei5fI) | Autumn mountains, New Hampshire |

Source image URLs:

- `https://images.unsplash.com/photo-1767825969732-10e7f0cc8020?w=1800&q=85&fit=crop&fm=jpg`
- `https://images.unsplash.com/photo-1779546089578-d695f2a13209?w=1400&q=85&fit=crop&fm=jpg`
- `https://images.unsplash.com/photo-1693479197264-64975a585bb1?w=1400&q=85&fit=crop&fm=jpg`

The service illustration and mountain navigation mark are original inline SVGs.
No generated images or official Scouting marks are used.

## From prototype to a real site

GitHub Pages hosts this **reviewed public-only static prototype** at its separate
`/prototype/` route. Existing homepage and handbook routes are not changed.
Pages cannot protect member JSON. The demonstration switch does not secure it.

For WordPress or Squarespace, keep event data separate from presentation. Port the
templates and styles into a scoped theme/block or component, rather than loading
the entire document into the live site. Map a supported calendar feed/API through
a future adapter to stable IDs, titles, start dates, deadlines, categories, and
public links. Do not scrape authenticated Scoutbook sessions or store private feed
URLs in front-end code. No adapter is implemented here.

Keep editorial text, media permissions, alternate text, captions, and anonymized
stories in a separate CMS collection keyed to the stable event ID. The current
JSON combines public schedule and editorial fields solely for easy local editing.
Unknown time zones, event durations, cancellation/update handling, and authoritative
source links must be resolved in the adapter contract before using a live feed.
Keep existing troop operations as the registration system of record.

Before using this as an operational troop calendar: verify all event facts and draft prose; replace
illustrative media with permission-cleared troop assets if desired; review privacy
and photo consent; add proper member authentication/authorization if needed.

## Optional browser checks

With the local server running and system Google Chrome installed:

```powershell
python -m pip install -r .\requirements-dev.txt
python -m unittest discover -s .\tests -v
```

`PROTOTYPE_URL` overrides the default server URL. Set `PROTOTYPE_SCREENSHOTS`
to an absolute scratch directory to capture desktop/mobile views. This is
development-only tooling; the prototype itself has no package dependencies.
