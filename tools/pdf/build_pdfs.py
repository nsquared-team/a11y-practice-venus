#!/usr/bin/env python3
"""Build the three itinerary PDFs used to test AAArdvark's PDF scanning.

All three come from one template and one stylesheet, so they look alike on the page.
Only the accessibility differs, and it is set by the "mode" of each itinerary:

  broken   mountains  Untagged, no title, no language.
  partial  volcanoes  Tagged, with four planted problems (search for PLANTED).
  clean    plains     Zero PDF/UA-1 failures.

Runs inside the image built from tools/pdf/Dockerfile. From the repo root:

  docker build -t venus-pdf tools/pdf
  docker run --rm -v "$PWD":/repo venus-pdf python /repo/tools/pdf/build_pdfs.py

Expected results are in docs/PDF-TEST-FILES.md.
"""

import io
import re
from html import escape, unescape
from pathlib import Path
from urllib.parse import quote

import pikepdf
from pikepdf import Array, Dictionary, Name
from weasyprint import HTML

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "pdfs"
SITE = "https://discovervenus.site/"

# Facts here must match packages.html. check_facts() fails the build if they drift apart.
# The day-by-day schedules are made up, using the descriptions in destinations.html.
ITINERARIES = {
    "mountains": {
        "mode": "broken",
        "name": "Mountains", "tier": "Standard", "tagline": "Highland Exploration",
        "from": "$15,000", "range": "$15,000 – $25,000", "days": "10-14 days",
        "group": "Up to 12 travelers", "ratio": "1:6 (guide to guests)",
        "gradient": "#667eea, #764ba2", "icon": "f6fc",
        "cover": ("iman-gozal-EPxVDc_xeWA-unsplash.jpg", "", "50% 70%"),
        "intro": "Explore the majestic highlands of Venus, including the towering peaks of Maxwell Montes and the rugged terrain of Ishtar Terra. Perfect for adventurous first-time visitors seeking spectacular mountain vistas.",
        "more": "You'll travel with a professional guide team, sleep in a standard hab-module, and take four to six surface excursions. Training before departure gets you ready for all of it.",
        "ideal": "First-time Venus travelers, photography enthusiasts, those seeking mountain adventures.",
        "destinations": ["Maxwell Montes", "Akna Montes", "Fortuna Tessera", "Lakshmi Planum"],
        "lead": "Ten days on the surface, with up to four more for travelers who want a slower finish.",
        "schedule": [
            ("Day 1", "Lakshmi Planum", "Land on the high plateau, move into your hab-module, and run through suit checks with your guides."),
            ("Day 2", "Lakshmi Planum", "Excursion 1: an easy walk across the plateau's smooth interior to get used to your suit."),
            ("Days 3–4", "Akna Montes", "Excursion 2: follow the ridges that wall in the western edge of the plateau."),
            ("Day 5", "Akna Montes", "A free day at camp to rest and take pictures before the big climb."),
            ("Days 6–8", "Maxwell Montes", "Excursions 3 and 4: climb the lower slopes of the highest mountains on Venus."),
            ("Days 9–10", "Fortuna Tessera", "Cross the rugged mosaic-like terrain, then collect your certificate of completion. Shorter trips depart."),
            ("Days 11–13", "Fortuna Tessera", "Longer trips: excursions 5 and 6 explore some of the oldest rock on the planet."),
            ("Day 14", "Lakshmi Planum", "Longer trips: return to the plateau for departure."),
        ],
        "photos": [("maxwell-montes.jpg", "", "Maxwell Montes at dusk"),
                   ("lakshmi-planum.jpg", "", "The night sky from Lakshmi Planum")],
        "inclusions": ["Round-trip space transit", "10-14 days surface exploration", "Standard hab-module accommodation", "All meals included", "Professional guide team", "All safety equipment", "Pre-departure training", "Certificate of completion"],
    },
    "volcanoes": {
        "mode": "partial",
        "name": "Volcanoes", "tier": "Premium", "tagline": "Volcanic Expedition",
        "from": "$30,000", "range": "$30,000 – $45,000", "days": "14-21 days",
        "group": "Up to 8 travelers", "ratio": "1:4 (guide to guests)",
        "gradient": "#f093fb, #f5576c", "icon": "f06d",
        "cover": ("vincentiu-solomon-ln5drpv_ImI-unsplash.jpg", "A shooting star crosses a purple, star-filled sky above a dark line of hills, with a red glow along the horizon.", "50% 100%"),
        "intro": "Witness the raw power of Venus's volcanic regions. Visit active lava flows at Maat Mons, explore the massive shield volcanoes, and experience geological wonders found nowhere else in the solar system.",
        "more": "Expert volcanologist guides lead every one of your eight to twelve excursions, and advanced thermal protection keeps you comfortable near the flows.",
        "ideal": "Adventure seekers, geology enthusiasts, experienced space travelers, those wanting the full Venus experience.",
        "destinations": ["Maat Mons (active volcano)", "Sapas Mons", "Theia Mons", "Gula Mons", "Beta Regio", "Atla Regio"],
        "lead": "Two weeks on the surface, with up to seven more days for travelers who want a second look at Maat Mons.",
        "schedule": [
            ("Day 1", "Beta Regio", "Land on a dome 3,000 km across, move into your hab-module, and get fitted for thermal protection."),
            ("Days 2–4", "Theia Mons", "Excursions 1 and 2: walk old lava flows and look out over the junction of three great rifts."),
            ("Days 5–7", "Gula Mons", "Excursions 3 and 4: climb the western flank with your volcanologist guides."),
            ("Days 8–10", "Sapas Mons", "Excursions 5 and 6: explore the volcano's unusual double flat-topped summit."),
            ("Days 11–13", "Maat Mons", "Excursions 7 and 8: watch active lava flows on the highest volcano on Venus."),
            ("Day 14", "Atla Regio", "Pick the pictures for your photo book over a farewell dinner. Shorter trips depart."),
            ("Days 15–17", "Atla Regio", "Longer trips: excursions 9 and 10 trace the lava plains between the volcanoes."),
            ("Days 18–20", "Maat Mons", "Longer trips: excursions 11 and 12 return to the active flows by night."),
            ("Day 21", "Atla Regio", "Longer trips: departure."),
        ],
        # PLANTED: these two photos have no alt text.
        "photos": [("sapas-mons.jpg", None, "Last light over Sapas Mons"),
                   ("theia-mons.jpg", None, "Night clouds above Theia Mons")],
        "inclusions": ["Round-trip space transit", "14-21 days surface exploration", "Enhanced hab-module accommodation", "Gourmet meals by trained chefs", "Expert volcanologist guides", "Advanced thermal protection", "Professional photography package", "Customizable spacesuit colors", "Commemorative photo book"],
    },
    "plains": {
        "mode": "clean",
        "name": "Plains", "tier": "Luxury", "tagline": "Leisurely Exploration",
        "from": "$50,000", "range": "$50,000 – $75,000", "days": "21-30 days",
        "group": "Up to 4 travelers (private)", "ratio": "1:2 (guide to guests)",
        "gradient": "#4facfe, #00f2fe", "icon": "f72e",
        "cover": ("mathias-elle-D7cGCdYIRvo-unsplash-cropped.jpg", "A full moon in a deep blue evening sky above green fields, farm buildings, and low hills.", "50% 67%"),
        "intro": "The ultimate Venus luxury experience. Traverse the vast planitiae at a relaxed pace, with private guides, personal chef service, and unlimited excursions. Our most comprehensive and comfortable package.",
        "more": "Your group has at most four travelers and one guide for every two of you. Go out as often as you like, or stay in your suite and watch the clouds.",
        "ideal": "Luxury travelers, those with accessibility needs, couples and small groups seeking privacy, repeat visitors.",
        "destinations": ["Lavinia Planitia", "Atalanta Planitia", "Sedna Planitia", "Guinevere Planitia", "Baltis Vallis (longest channel)", "Artemis Corona", "Plus 4-6 additional sites of choice"],
        "lead": "Three weeks on the surface, with up to nine more days to see more sites of your choice.",
        "schedule": [
            ("Day 1", "Lavinia Planitia", "Land on the southern plains, settle into your suite, and meet your guide, chef, and concierge."),
            ("Days 2–4", "Lavinia Planitia", "Tour the long ridge belts that cross the lowlands, at whatever pace you like."),
            ("Days 5–7", "Artemis Corona", "See the largest corona on Venus, a ring of ridges and troughs 2,600 km wide."),
            ("Days 8–10", "Guinevere Planitia", "Wide-open plains, long lunches, and a portrait session with your photographer."),
            ("Days 11–12", "Sedna Planitia", "Ride out across the northern lowlands on a private day tour."),
            ("Days 13–15", "Baltis Vallis", "Follow part of a lava channel more than 6,800 km long, longer than the Nile."),
            ("Days 16–17", "Atalanta Planitia", "Quiet days on the plains near the north pole."),
            ("Days 18–21", "Your choice", "Visit four more sites, planned with your concierge. Shorter trips depart on day 21."),
            ("Days 22–30", "Your choice", "Longer trips: add up to two more sites, then depart on day 30."),
        ],
        "photos": [("atalanta-planitia.jpg", "The Milky Way rises through a blue and violet sky behind the dark outlines of tall trees.", "Stargazing at Atalanta Planitia"),
                   ("baltis-vallis.jpg", "Curtains of pink and green light glow in a cloudy sky above a line of trees.", "Evening lights over Baltis Vallis")],
        "inclusions": ["Premium round-trip space transit", "21-30 days surface exploration", "Luxury habitat suites", "Personal chef service", "Private guide (1:2 ratio)", "Unlimited surface excursions", "Private photographer", "Fully customized spacesuit", "24/7 dedicated concierge", "Authentic Venus rock sample"],
    },
}

NOT_INCLUDED = ["Personal items", "Optional add-ons", "Trip insurance (recommended)", "Gratuities for crew"]


def check_facts(d):
    """Stop the build if anything taken from packages.html no longer appears there."""
    page = unescape(re.sub(r"<[^>]+>", " ", (REPO / "packages.html").read_text()))
    page = re.sub(r"\s+", " ", page).lower()
    facts = [d["name"], d["tier"], d["tagline"], d["from"], d["range"], d["days"], d["group"],
             d["ratio"], d["intro"], d["ideal"], *d["destinations"], *d["inclusions"], *NOT_INCLUDED]
    missing = [f for f in facts if f.lower() not in page]
    if missing:
        raise SystemExit(f"{d['name']}: not found in packages.html: {missing}")


def icon(code, color):
    """A Font Awesome glyph as an SVG background, so it is decoration rather than text."""
    font = (REPO / "webfonts/fa-solid-900.svg").read_text()
    tag = re.search(rf'<glyph[^>]*unicode="&#x{code};"[^>]*>', font).group(0)
    path = re.search(r'\sd="([^"]+)"', tag).group(1)
    width = (re.search(r'horiz-adv-x="(\d+)"', tag) or ("", "512"))[1]  # 512 is the font's default
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -448 {width} 512">'
           f'<path fill="{color}" transform="scale(1 -1)" d="{path}"/></svg>')
    return f"url('data:image/svg+xml,{quote(svg)}')"


def build_html(key, d):
    def e(text):
        return escape(text, quote=False).replace("'", "’")

    broken, partial = d["mode"] == "broken", d["mode"] == "partial"

    def img(file, alt, attrs):
        alt = "" if alt is None else f' alt="{e(alt)}"'
        return f'<img src="images/{file}"{alt} {attrs}>'

    # PLANTED (volcanoes): the sub-heading after an H2 is an H4, so H3 is skipped.
    sub = "h4" if partial else "h3"
    # PLANTED (volcanoes): every header cell is an ordinary data cell.
    col = "<td class=col>{}</td>" if partial else '<th scope="col" class=col>{}</th>'
    row = "<td class=row>{}</td>" if partial else '<th scope="row" class=row>{}</th>'

    head = "" if broken else f"<title>{e(d['name'])} Package Itinerary - Discover Venus</title>"
    cover, cover_alt, position = d["cover"]
    facts = [("Price", f"From {d['from']}"), ("On the surface", d["days"]),
             ("Group size", d["group"]), ("Guide ratio", d["ratio"])]
    li = lambda items: "".join(f"<li>{e(i)}</li>" for i in items)

    return f"""<!DOCTYPE html>
<html{'' if broken else ' lang="en"'}><head><meta charset="utf-8">{head}
<style>
.strip {{ background: linear-gradient(90deg, {d['gradient']}); }}
.panel {{ background-image: {icon(d['icon'], '#f0c97a')}; }}
.checks li {{ background-image: {icon('f00c', '#1e7e34')}; }}
</style></head><body>
<section>
  <div class=cover>
    {img("logo-f.png", "Discover Venus", "class=logo")}
    {img(cover, cover_alt, f'class=photo style="object-position: {position}"')}
    <div class=strip></div>
    <div class=panel>
      <p class=eyebrow>{e(d['tier'])} package</p>
      <h1>{e(d['name'])} Itinerary</h1>
      <p class=tagline>{e(d['tagline'])}</p>
    </div>
  </div>
  <ul class=facts>{"".join(f"<li><p class=label>{e(k)}</p><p class=value>{e(v)}</p></li>" for k, v in facts)}</ul>
  <div class="columns intro">
    <section class=intro-text><h2>About this trip</h2>
      <p>{e(d['intro'])}</p>
      <p>{e(d['more'])}</p>
      <p><strong>Ideal for:</strong> {e(d['ideal'])}</p></section>
    <section><h2>Where you’ll go</h2><ul class=bullets>{li(d['destinations'])}</ul></section>
  </div>
</section>
<section class=page><h2>Day by day</h2>
  <p class=lead>{e(d['lead'])}</p>
  <table>
    <caption>Daily schedule for the {e(d['name'])} package</caption>
    <thead><tr>{"".join(col.format(c) for c in ("Days", "Where", "What you’ll do"))}</tr></thead>
    <tbody>{"".join(f"<tr>{row.format(e(a))}<td class=where>{e(b)}</td><td>{e(c)}</td></tr>" for a, b, c in d['schedule'])}</tbody>
  </table>
  <div class=photos>{"".join(f'<div>{img(f, alt, "")}<p class=caption>{e(cap)}</p></div>' for f, alt, cap in d['photos'])}</div>
</section>
<section class="page block"><h2>What’s included</h2>
  <ul class=checks>{li(d['inclusions'])}</ul>
  <{sub} class=h3>Not included</{sub}>
  <ul class=bullets>{li(NOT_INCLUDED)}</ul>
</section>
<section class="block pricebox"><h2>Price</h2>
  <p class=price>{e(d['range'])}</p>
  <p>The {e(d['name'])} package starts at {e(d['from'])}. <a href="{SITE}packages.html">Compare all three packages</a> to see how it stacks up.</p>
</section>
<section class=book><h2>Book your trip</h2>
  <p>Ready to go? Reserve your place online and we’ll schedule your training and medical clearance.</p>
  <p><a class=button href="{SITE}booking.html?package={key}">Book the {e(d['name'])} package</a></p>
  <p>Have a question first? <a href="{SITE}contact.html">Contact our travel consultants</a>.</p>
</section>
</body></html>"""


# Structure tree cleanup. WeasyPrint's tags are valid but noisy: every line of text gets its
# own Span, layout wrappers become Div or NonStruct, and page footers are tagged as content.

def kids(node):
    k = node.get("/K")
    return [] if k is None else list(k) if isinstance(k, Array) else [k]


def is_element(k):
    return isinstance(k, Dictionary) and "/S" in k


def tidy(node):
    """Fold wrapper elements into their parents, leaving only tags that mean something."""
    out = []
    for k in kids(node):
        if is_element(k):
            tidy(k)
            # A list set in columns comes out as one list per column, nested in the real list.
            column = k.S == Name.L and node.S == Name.L
            if column or k.S in (Name.Span, Name.NonStruct, Name.Div):
                for inner in kids(k):
                    if is_element(inner):
                        inner.P = node
                    elif isinstance(inner, int) and k.Pg.objgen != node.get("/Pg", k.Pg).objgen:
                        raise SystemExit("Text folded into a parent on another page")
                    out.append(inner)
                continue
        out.append(k)
    node.K = Array(out)


def walk(node):
    yield node
    for k in kids(node):
        if is_element(k):
            yield from walk(k)


def clean_structure(pdf):
    root = pdf.Root.StructTreeRoot
    document = kids(root)[0]
    tidy(document)

    owner = {}  # (page, MCID) -> structure element
    links = {}  # annotation -> structure element
    for node in walk(document):
        for k in kids(node):
            if isinstance(k, int):
                owner[node.Pg.objgen, k] = node
            elif not is_element(k):
                links[k.Obj.objgen] = node
        if node.S == Name.Figure:
            # WeasyPrint writes BBox in CSS pixels from the top; PDF wants points from the bottom.
            x1, y1, x2, y2 = (float(v) * 0.75 for v in node.A.BBox)
            top = float(node.Pg.MediaBox[3])
            node.A.BBox = Array([round(v, 2) for v in (x1, top - y2, x2, top - y1)])
        elif node.S in (Name.TH, Name.TD):
            # Simple table: Scope says everything, so drop the per-cell ID and Headers lists.
            for name in ("/ID", "/A"):
                if name in node:
                    del node[name]
        elif node.S == Name.L:
            bullets = any(g.S == Name.Lbl for item in kids(node) for g in kids(item))
            node.A = Dictionary(O=Name.List, ListNumbering=Name.Disc if bullets else Name("/None"))
    for node in walk(document):
        if node.S == Name.TR:
            in_head = node.P.S == Name.THead
            for cell in kids(node):
                if cell.S == Name.TH:
                    cell.A = Dictionary(O=Name.Table, Scope=Name.Column if in_head else Name.Row)

    # Rebuild the parent tree, and mark page footers as artifacts.
    nums = Array()
    annotations = []
    for i, page in enumerate(pdf.pages):
        ops, mine = [], {}
        for operands, op in pikepdf.parse_content_stream(page):
            if str(op) == "BDC" and "/MCID" in operands[1]:
                mcid = int(operands[1].MCID)
                if (page.objgen, mcid) in owner:
                    mine[mcid] = owner[page.objgen, mcid]
                else:
                    operands = [Name.Artifact, Dictionary(Type=Name.Pagination, Subtype=Name.Footer)]
            ops.append((operands, op))
        page.Contents = pdf.make_stream(pikepdf.unparse_content_stream(ops))
        page.StructParents = i
        nums.extend([i, pdf.make_indirect(Array([mine.get(m) for m in range(max(mine) + 1)]))])
        annotations += list(page.get("/Annots", []))
    for i, annotation in enumerate(annotations, start=len(pdf.pages)):
        annotation.StructParent = i
        nums.extend([i, links[annotation.objgen]])
    root.ParentTree = pdf.make_indirect(Dictionary(Nums=nums))
    root.ParentTreeNextKey = len(pdf.pages) + len(annotations)


def build(key, d):
    check_facts(d)
    css = REPO / "tools/pdf/itinerary.css"
    options = {} if d["mode"] == "broken" else {"pdf_variant": "pdf/ua-1"}
    raw = HTML(string=build_html(key, d), base_url=f"{REPO}/").write_pdf(
        stylesheets=[css], optimize_images=True, jpeg_quality=80, dpi=150, **options)

    with pikepdf.open(io.BytesIO(raw)) as pdf:
        if d["mode"] != "broken":
            clean_structure(pdf)
            descriptions = {
                "packages.html": "Compare all three packages on the Discover Venus website",
                f"booking.html?package={key}": f"Book the {d['name']} package on the Discover Venus website",
                "contact.html": "Contact our travel consultants through the Discover Venus website",
            }
            for page in pdf.pages:
                for annotation in page.get("/Annots", []):
                    if d["mode"] == "partial":
                        del annotation["/Contents"]  # PLANTED: links have no description.
                    else:
                        annotation.Contents = descriptions[str(annotation.A.URI).removeprefix(SITE)]
        else:
            # XMP metadata with no title in it, so the missing title is reported as exactly that.
            with pdf.open_metadata(set_pikepdf_as_editor=False) as meta:
                meta["xmp:CreatorTool"] = "WeasyPrint"
        path = OUT / f"{key}-itinerary.pdf"
        pdf.remove_unreferenced_resources()
        pdf.save(path, deterministic_id=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
        print(f"{path.relative_to(REPO)}  {len(pdf.pages)} pages  {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for key, d in ITINERARIES.items():
        build(key, d)
