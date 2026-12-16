---
name: Troop adventure calendar
description: A portable outdoor field journal with legible planning tools.
colors:
  pine: "#193b30"
  deep: "#102b23"
  trail: "#def09b"
  frost: "#dfeaf0"
  ink: "#20342b"
  muted: "#556259"
  paper: "#f5f6ef"
  white: "#fff"
  line: "#d3d9ce"
typography:
  display:
    fontFamily: 'Impact, "Arial Narrow", "Franklin Gothic Medium", sans-serif'
    fontWeight: 400
    lineHeight: 0.98
    letterSpacing: "-.015em"
  headline:
    fontSize: "clamp(2.7rem,5vw,4.2rem)"
  body:
    fontFamily: '"Segoe UI", Arial, sans-serif'
    fontSize: "16px"
    lineHeight: 1.6
rounded:
  square: "0"
  filter: "24px"
spacing:
  inline-small: "12px"
  inline: "20px"
  group: "24px"
  panel: "28px"
components:
  button-primary:
    backgroundColor: "{colors.pine}"
    textColor: "{colors.white}"
    rounded: "{rounded.square}"
    padding: "14px 22px"
  button-primary-hover:
    backgroundColor: "{colors.deep}"
  button-trail:
    backgroundColor: "{colors.trail}"
    textColor: "{colors.deep}"
    rounded: "{rounded.square}"
    padding: "14px 22px"
  button-outline:
    backgroundColor: "transparent"
    textColor: "{colors.pine}"
    rounded: "{rounded.square}"
    padding: "14px 22px"
---

# Design System: Troop adventure calendar

## Overview

**Creative North Star: "Outdoor field journal"**

Forest-green framing, frost-toned preparation areas, chartreuse trail markers, compressed display lettering, and landscape photography establish the built editorial world. This records the isolated local prototype, not a replacement identity for the existing site.

Expressive story areas coexist with restrained planning surfaces. Calendar, list, logistics, and synthetic preparation controls use clear body type and visible structure rather than oversized display treatment.

**Key Characteristics:**
- Image-led stories; practical dates and preparation remain explicit.
- Flat, square editorial layouts with selective rounded markers.
- System fonts and responsive, keyboard-visible controls.

## Colors

### Primary
- **Pine / Deep:** identity framing, primary controls, archive and footer surfaces; deep darkens primary-button hover.
- **Trail:** high-emphasis actions, member notice, and closing invitation.

### Secondary
- **Frost:** preparation and member-preview panels; cool separation from editorial paper.

### Neutral
- **Paper / White:** page ground and logistics or field surfaces.
- **Ink / Muted:** primary reading and supporting metadata.
- **Line:** thin separators, calendar structure, and quiet control borders.

**The Trail Marker Rule.** Chartreuse marks invitation and emphasis; normal planning text stays ink on a light ground.

## Typography

**Display Font:** Impact with Arial Narrow, Franklin Gothic Medium, and sans-serif fallbacks.
**Body Font:** Segoe UI with Arial and sans-serif fallbacks.

Display headings are compressed and usually uppercase; body-family titles keep operational content readable. There is no single mathematical type scale.

- Hero display uses a fluid range (`clamp(4.5rem,8vw,7.8rem)`); section headings use the headline token.
- Page and detail headings have their own fluid display ranges; mobile assigns smaller, explicit sizes.
- Operational titles use body-family weights around (650–750), generally (20–30px).
- Body copy starts at the body token; detail prose grows to (17px), with reading widths commonly limited to (65ch).
- Supporting labels and metadata commonly use (11–13px); selected labels are uppercase and tracked.

**The Two Voices Rule.** Display type introduces the adventure; body type carries calendar headings, event titles, logistics, and controls.

## Layout

The main wrapper is centered with a maximum width (1320px) and horizontal padding (6%). Story and outing grids pair unequal columns (1.3fr / 1fr); details pair narrative with logistics. Thin rules organize open rows rather than enclosing every item.

Spacing is contextual, not a rigid scale: recurring gaps and padding use the frontmatter steps, while editorial sections have larger breathing room. Text, image, and date blocks align deliberately.

At widths up to (1000px), masthead density and detail gaps tighten. At widths up to (720px), story, outing, detail, and footer columns stack; navigation becomes collapsible and the hero action spans its row. Calendar cells retain seven columns with compact event labels and a mobile note; the list remains an alternative. Wide screens from (1600px) increase hero height.

## Elevation & Depth

Ordinary surfaces are flat, separated by color, spacing, and thin borders. Dark directional gradients support hero-copy legibility over photography. The image dialog alone uses a pronounced shadow and dark backdrop; this is not a general card-elevation system.

## Shapes

Buttons and editorial image areas are square. Category filters are pill-shaped using the filter radius; the current-day marker, hero stamp, and service illustration use circles. Borders are generally (1px); rounding is intentional, not universally prohibited.

## Components

- **Buttons:** primary pine/white, trail/deep emphasis, or transparent pine outline; minimum primary height (49px). Primary hover deepens; outline hover adds a pale tonal fill.
- **Filters and view switch:** selected state uses pine with white text, tied to the pressed attribute. Unselected filters are transparent with quiet borders.
- **Story and outing cards:** open, borderless compositions with cropped imagery, separate copy, date blocks, and disclosure labels; outing copy ends at a thin rule.
- **Calendar and list:** seven-column ruled cells with toned event links; lists use date/title/action rows. Event hover underlines; meeting events have a neutral tonal variant.
- **Logistics and preparation:** white bordered logistics panel; frost preparation panel. Selects use white fill and a visible border; checkboxes use pine accent.
- **Navigation:** sticky paper masthead; links gain a pine underline on hover/current state. Mobile navigation opens beneath the brand row.
- **Shared states:** keyboard focus uses a blue outline (3px) offset (5px); disabled buttons fade and show a wait cursor. Image hover scales gently (1.035 over 450ms); reduced-motion preferences remove transitions and smooth scrolling.

## Do's and Don'ts

### Do:
- **Do** preserve distinct editorial and operational type roles.
- **Do** retain visible focus, image-overlay contrast, reduced-motion handling, and calendar/list alternatives.
- **Do** label illustrative stock and editorial or synthetic content honestly.

### Don't:
- **Don't** turn practical calendar and preparation screens into a display-type poster.
- **Don't** apply pill corners or dialog shadows to every card.
- **Don't** present stock landscapes as troop photography or a member-preview switch as authentication.
