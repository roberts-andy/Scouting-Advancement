# Scouting Advancement

Parent and counselor resources, with a revised edition of the
**Bolton Troop 1 Handbook: A Guide for Scouts and Parents**, based on its September 2013 edition.

## Court of honor planner

[Open the planner](court-of-honor/). Upload a Scoutbook troop recognition report
CSV with `Name`, `Type`, and `Recognition` columns, then generate an editable,
printable ceremony script, shopping list, and setup instructions. The individual recognition rows
are used; the report's summary section is ignored. Uploads are processed locally
in the browser and are not saved or sent by the page. Printed pages and saved
PDFs contain Scout information.

The unit, location, and ceremony date default to Troop 1 Bolton, David Hall,
and the current local date; each can be changed before generating a script.

Review the draft and counts against official records. Card quantities are
estimates: confirm the correct pocket certificates or recognition cards,
availability, and purchase requirements for each recognition with the Scout
Shop. The script is a starting point for the troop's own ceremony; edits are
replaced when resources are generated again. Special guests, invocation,
announcements, and Scoutmaster minute details can be added to the script or
provided separately. For bag order, names without a
comma are sorted using their final word as the surname (excluding common
suffixes); check compound surnames and duplicate names against troop records.

## Converted handbook

- [Read the site](handbook/index.html)
- [Browse the Markdown contents and chapter links](handbook/README.md)
- [Chapter Markdown files](handbook/chapters/)
- [Original 44-page PDF](handbook/source/bolton-troop-1-handbook-2013.pdf)
- [Unedited, page-delimited text extraction](handbook/source/extracted-layout.txt)
- [Editorial audit and update decisions](reviews/2013-handbook-editorial-audit.md)

The handbook includes all eleven chapters and an appendix of unresolved items;
the historical parent interest survey remains only in the original PDF and text
extraction. Publication does not establish committee approval. Local details
and other decisions still need troop confirmation; consult the
[appendix](handbook/chapters/12-unresolved-items.md) and current official guidance.
The [original PDF](handbook/source/bolton-troop-1-handbook-2013.pdf) remains unchanged.

## Editing and rebuilding

Edit `handbook/README.md` for the contents or the corresponding file in
`handbook/chapters/`, then run from the repository root using PowerShell 7:

```powershell
.\scripts\build-handbook.ps1
```

Check source coverage and local links after rebuilding:

```powershell
python .\scripts\test-handbook.py
```

Commit the Markdown and the corresponding generated HTML, including
`handbook/index.html` for the contents and the `.html` pages alongside their
chapter Markdown files. The build uses
PowerShell's bundled Markdown renderer; it needs no downloaded packages, browser
JavaScript libraries, Jekyll theme, or external assets. The HTML template lives in
`scripts/handbook-template.html`; the chapter sidebar is generated from the
contents in `handbook/README.md`. JavaScript enhances the responsive menu and
current-section indicator; links and the expanded menu still work without it.
The shared visual theme for the homepage and all sections lives in
`assets/site.css`. The handbook's reading and chapter navigation styles live in
`handbook/assets/handbook.css`.

The handbook navigation and link presentation are adapted from the
[IQP Writing Guide](https://github.com/ProfRobertsWPI/iqp), which is dedicated
to the public domain under [CC0 1.0](https://github.com/ProfRobertsWPI/iqp/blob/main/LICENSE).
No guide text or institutional branding is reused.

The site's blue navigation, neutral workspace, and panel styling are inspired by
public [Scoutbook Plus help screenshots](https://help.scoutbook.scouting.org/knowledge-base/getting-a-unit-started-in-scoutbook/).
No Scoutbook logos or branding are used.

For a local preview with Python:

```powershell
python -m http.server 8000 --bind 127.0.0.1
```

Open `http://localhost:8000/handbook/`. Stop the server with Ctrl+C when finished.
The Markdown links point to Markdown files for GitHub; the build translates them
to the equivalent HTML links for the site. The Markdown also reads directly on GitHub.

## Hosting on GitHub Pages

No hosting or repository settings have been changed by this conversion.

1. Review the content and confirm you have permission to publish the handbook,
   cover photograph, and PDF. The original does not state a redistribution
   license; this repository's software license does not establish those rights.
   The handbook contains historical names, contacts, and local procedures.
2. Merge or copy the reviewed changes to your intended publishing branch
   (normally `main`).
3. If you choose to publish, open **Settings > Pages**, select **Deploy from a
   branch**, then choose that branch and **/(root)** and save.
4. Use the site URL GitHub reports. The handbook is at `handbook/` beneath that
   URL; the root home page includes a link to it.

The checked-in static HTML works under a repository project-site prefix as well
as a custom domain because all local links are relative. Do not select `docs/`;
the site entry point is in the repository root. No Actions workflow is required.

## Conversion provenance and limitations

Source: user-provided `201721921461731416914554449.pdf`, 44 pages, dated September
2013. The local original was read only. The repository PDF is a byte-for-byte copy.
The transcription was extracted locally using Xpdf `pdftotext` 4.06; no OCR was
needed. The raw layout extraction is included for independent comparison.

- PDF page 1 supplies the title. The historical cover image was extracted without
  recompression but is not shown in the revised handbook.
- Printed contents on pages 2-4 are replaced by linked web contents; the printed
  version remains in the PDF and extracted text.
- Body text on pages 5-41 was originally transcribed with headings, paragraphs,
  and lists reflowed. It has since been selectively revised; source page markers
  indicate the original location, not verbatim correspondence.
- The historical survey on pages 42-44 is not included in the revised handbook;
  it remains in the original PDF and unedited text extraction.
- Selected wording, typos, terminology, safety and advancement guidance, and
  links have been updated. Other historical local details remain for troop
  review. The original PDF and extraction preserve the 2013 wording.
- Text wrapping, fonts, decorative list bullets, page numbers, and exact
  pagination are not reproduced. The PDF has one substantive embedded image
  (the cover photograph); its other image objects are small list-marker glyphs
  and their masks, represented as Markdown bullets.
- A full visual rendering comparison of every PDF page was not available:
  no local PDF renderer was installed, and downloading one failed at TLS
  negotiation. Text coverage and the extracted figure were inspected locally.
  Consult the retained PDF for exact visual layout.
