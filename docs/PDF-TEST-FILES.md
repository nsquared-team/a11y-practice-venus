# PDF Test Files

Three travel itineraries for testing AAArdvark's PDF scanning, which checks PDFs against PDF/UA-1. They look equally polished on the page. The differences are in the tags and metadata, where a scanner or a screen reader would find them.

| File | Expected result | veraPDF failures |
|------|-----------------|-----------------:|
| `pdfs/mountains-itinerary.pdf` | **Fail.** Badly broken. | 295, across 12 rules |
| `pdfs/volcanoes-itinerary.pdf` | **Fail.** Partly broken. | 9, across 4 rules |
| `pdfs/plains-itinerary.pdf` | **Pass.** Clean. | 0 |

Each file is linked from its "Download Itinerary" button on `packages.html`. Once published, they're at `https://discovervenus.site/pdfs/`.

Results are from veraPDF 1.30.4, PDF/UA-1 profile, checked December 10, 2026. Rule IDs are the PDF/UA-1 clause followed by veraPDF's test number. AAArdvark may group or count the same problems differently.

"Manual check only" means the problem is in the file, but veraPDF doesn't report it.

---

## Mountains: badly broken

**File:** `pdfs/mountains-itinerary.pdf`

**Expected result:** fail. AAArdvark should not treat it as an image-only scan, because all of its text is real and selectable.

### Planted problems

| Problem | Where | Reported as |
|---------|-------|-------------|
| No tags | Whole document | 7.1-11, 6.2-1, 7.1-3, 7.18.5-1, 7.18.3-1 |
| No document title | Document properties | 7.1-9, 7.1-10 |
| No language | Whole document | 7.2-34, 7.2-2 |
| Images with no alt text | 4 images: the logo, the cover photo, and two photos on page 2 | **Manual check only** |

veraPDF looks for alt text on Figure tags. This file has no tags, so there are no Figure tags to check. The images are counted under 7.1-3 (untagged content) instead.

### Rules reported

| Rule | Failures | What it means |
|------|---------:|---------------|
| 7.1-3 | 168 | Content is neither tagged nor marked as decoration |
| 7.2-34 | 104 | Text has no language |
| 7.2-2 | 8 | Bookmarks have no language |
| 7.18.1-2 | 3 | Links have no description |
| 7.18.5-1 | 3 | Links aren't tagged as links |
| 7.18.5-2 | 3 | Links have no description (a second rule for the same 3 links) |
| 5-1 | 1 | The file doesn't identify itself as PDF/UA |
| 6.2-1 | 1 | The file isn't marked as tagged |
| 7.1-9 | 1 | No title in the metadata |
| 7.1-10 | 1 | The file isn't set to show its title in the window's title bar |
| 7.1-11 | 1 | No tag tree |
| 7.18.3-1 | 1 | Tab order isn't set on a page with links |

Three of these weren't planted but are normal for a file this broken: 5-1, 7.18.1-2, and 7.18.5-2.

---

## Volcanoes: partly broken

**File:** `pdfs/volcanoes-itinerary.pdf`

**Expected result:** fail, on only the problems below. The file is tagged and has a title and a language.

### Planted problems

| Problem | Where | Reported as |
|---------|-------|-------------|
| Two photos with no alt text | Page 2: "Last light over Sapas Mons" and "Night clouds above Theia Mons" | 7.3-1 |
| Skipped heading level | Page 3: "Not included" is an H4 right after an H2 | 7.4.2-1 |
| Links with no description | Page 3: all 3 links | 7.18.5-2, 7.18.1-2 |
| Table header cells not marked as headers | Page 2: all 12 header cells in the schedule (3 column, 9 row) are tagged TD instead of TH | **Manual check only** |

The logo and cover photo do have alt text, so a scanner should report two images, not four.

### Rules reported

| Rule | Failures | What it means |
|------|---------:|---------------|
| 7.18.1-2 | 3 | Links have no description |
| 7.18.5-2 | 3 | Links have no description (a second rule for the same 3 links) |
| 7.3-1 | 2 | Images have no alt text |
| 7.4.2-1 | 1 | Heading level skipped |

---

## Plains: clean

**File:** `pdfs/plains-itinerary.pdf`

**Expected result:** pass. If AAArdvark reports a PDF/UA-1 failure here, check whether it's a false positive.

**Planted problems:** none.

**Rules reported:** none. All 106 rules passed.

The tag tree was also reviewed by hand:

- **Headings:** one H1, then H2s, with an H3 under "What's included". No levels are skipped.
- **Reading order:** matches the page from top to bottom.
- **Lists:** all 4 are real lists.
- **Table:** has a caption, 3 column headers, and 9 row headers.
- **Images:** all 4 have alt text that describes what they show.
- **Links:** all 3 have descriptions.
- **Page footers:** marked as decoration, so screen readers skip them.

---

## Rebuilding the files

You need Docker. Nothing else gets installed on your computer. From the top folder of the repo:

```bash
docker build -t venus-pdf tools/pdf
docker run --rm -v "$PWD":/repo venus-pdf python /repo/tools/pdf/build_pdfs.py
```

To check a file with veraPDF:

```bash
docker run --rm -v "$PWD/pdfs":/data:ro verapdf/cli -f ua1 --format xml /data/plains-itinerary.pdf
```

Names, prices, and inclusions come from `packages.html`. If those change there, the build stops and lists what no longer matches. The day-by-day schedules are made up.

The planted problems are marked `PLANTED` in `tools/pdf/build_pdfs.py`, except for mountains, where the whole file is built without tags. If you change any of them, update the results above.
