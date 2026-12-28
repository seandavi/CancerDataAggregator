"""Draw the three SVG diagrams of vignettes/crdc.qmd.

Run from the package root:  python3 dev/make-crdc-figures.py
"""

from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "vignettes" / "figures"

# Light tints of Okabe-Ito colors; black text stays readable on all of them.
ORANGE, BLUE, GREEN = "#fbe3ba", "#cfe8f8", "#c5e9dc"
GRAY, WHITE, INK, LINE = "#ececec", "#ffffff", "#111111", "#444444"


def text(x, y, s, size=13, anchor="middle", bold=False, italic=False):
    weight = ' font-weight="bold"' if bold else ""
    style = ' font-style="italic"' if italic else ""
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}"'
        f"{weight}{style}>{escape(s)}</text>"
    )


def box(x, y, w, h, fill, title, lines=(), dashed=False, size=12):
    dash = ' stroke-dasharray="6 4"' if dashed else ""
    out = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" '
        f'fill="{fill}" stroke="{LINE}" stroke-width="1.3"{dash}/>',
        text(x + w / 2, y + 20, title, 14, bold=True),
    ]
    out += [
        text(x + w / 2, y + 39 + 16 * i, line, size) for i, line in enumerate(lines)
    ]
    return "".join(out)


def line(points, arrow=True):
    path = " ".join(f"{x},{y}" for x, y in points)
    head = ' marker-end="url(#arrow)"' if arrow else ""
    return (
        f'<polyline points="{path}" fill="none" stroke="{LINE}" '
        f'stroke-width="1.5"{head}/>'
    )


def legend(x, y, items):
    out = [text(x, y + 12, "Legend:", 12, "start", bold=True)]
    x += 62
    for fill, dashed, label in items:
        dash = ' stroke-dasharray="4 3"' if dashed else ""
        out.append(
            f'<rect x="{x}" y="{y}" width="20" height="14" rx="3" fill="{fill}" '
            f'stroke="{LINE}"{dash}/>'
        )
        out.append(text(x + 27, y + 12, label, 12, "start"))
        x += 45 + 6.6 * len(label)
    return "".join(out)


def write(name, width, height, title, body):
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" '
        f'font-family="DejaVu Sans, Arial, sans-serif" fill="{INK}">'
        f"<title>{escape(title)}</title>"
        '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M0,0L10,5L0,10z" fill="{LINE}"/></marker></defs>'
        f'<rect width="{width}" height="{height}" fill="{WHITE}"/>'
        f"{''.join(body)}</svg>\n"
    )
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(svg)


def who_is_who():
    body = [
        box(
            20,
            40,
            220,
            160,
            ORANGE,
            "Research program",
            [
                "pays for and makes data",
                "",
                "TCGA, TARGET, CPTAC,",
                "HTAN, CCDI",
            ],
        ),
        box(
            370,
            40,
            260,
            160,
            BLUE,
            "Data commons",
            [
                "stores data and gives access",
                "",
                "GDC, PDC, IDC, GC,",
                "ICDC, CTDC, PSDC",
            ],
        ),
        box(
            760,
            40,
            220,
            160,
            BLUE,
            "Portal and API",
            [
                "a commons' website and",
                "programming interface",
                "",
                "where you search",
                "and download",
            ],
        ),
        line([(240, 120), (368, 120)]),
        text(305, 110, "submits data", 12),
        line([(630, 120), (758, 120)]),
        text(695, 110, "serves", 12),
        box(
            20,
            300,
            220,
            130,
            GRAY,
            "TCIA",
            [
                "de-identifies and",
                "publishes cancer images;",
                "not a CRDC commons",
            ],
        ),
        box(
            265,
            300,
            220,
            130,
            GREEN,
            "CDA",
            [
                "copies descriptions from",
                "six commons and links",
                "records of one subject",
            ],
        ),
        box(
            515,
            300,
            220,
            130,
            GREEN,
            "DCF",
            [
                "gives files permanent",
                "identifiers (DRS) and",
                "checks who may read",
            ],
        ),
        box(
            760,
            300,
            220,
            130,
            GRAY,
            "dbGaP",
            [
                "where you apply to use",
                "controlled human data",
            ],
        ),
        line([(130, 298), (130, 250), (385, 250), (385, 202)]),
        text(137, 242, "public DICOM images go to IDC", 12, "start"),
        line([(435, 298), (435, 202)]),
        text(442, 280, "reads", 12, "start"),
        line([(585, 298), (585, 202)]),
        text(592, 280, "serves", 12, "start"),
        line([(870, 298), (870, 255), (615, 255), (615, 202)]),
        text(752, 247, "permits access", 12),
        legend(
            20,
            455,
            [
                (ORANGE, False, "makes data"),
                (BLUE, False, "stores and serves data"),
                (GREEN, False, "CRDC service across commons"),
                (GRAY, False, "outside CRDC"),
            ],
        ),
    ]
    write(
        "crdc-map.svg",
        1000,
        485,
        "Programs, data commons, portals and services around the CRDC",
        body,
    )


def table_box(x, y, name, rows, fill=BLUE, dashed=False):
    w, h = 250, 34 + 17 * len(rows)
    dash = ' stroke-dasharray="6 4"' if dashed else ""
    out = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{WHITE}" '
        f'stroke="{LINE}" stroke-width="1.3"{dash}/>',
        f'<rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="26" rx="4" '
        f'fill="{fill}"/>',
        text(x + w / 2, y + 19, name, 14, bold=True),
    ]
    for i, row in enumerate(rows):
        note = row.startswith("1 row")
        out.append(text(x + 10, y + 45 + 17 * i, row, 11.5, "start", italic=note))
    return "".join(out)


def er():
    def rel(a, b, card_a, card_b, pos_a, pos_b):
        return "".join(
            [
                line([a, b], False),
                text(*pos_a, card_a, 12, bold=True),
                text(*pos_b, card_b, 12, bold=True),
            ]
        )

    body = [
        table_box(
            20,
            90,
            "observation",
            [
                "PK observation_id_alias",
                "FK subject_id",
                "diagnosis, stage, grade, ...",
                "1 row = one record from one commons",
            ],
        ),
        table_box(
            20,
            260,
            "treatment",
            [
                "PK treatment_id_alias",
                "FK subject_id",
                "treatment_type, therapeutic_agent",
                "1 row = one treatment record",
            ],
        ),
        table_box(
            20,
            430,
            "subject_upstream",
            [
                "FK subject_id",
                "upstream_source, upstream_field",
                "upstream_id",
                "1 row = one identifier at a commons",
            ],
        ),
        table_box(
            375,
            260,
            "subject",
            [
                "PK subject_id",
                "species, year_of_birth, race, ...",
                "subject_data_at_gdc, ... _pdc",
                "1 row = one person or dog",
            ],
            ORANGE,
        ),
        table_box(
            375,
            60,
            "subject_project",
            [
                "FK subject_id",
                "FK project_id",
                "1 row = a subject in a project",
            ],
        ),
        table_box(
            730,
            60,
            "project",
            [
                "PK project_id",
                "project_type, project_short_name",
                "1 row = a program, project, study,",
                "collection or dbGaP study",
            ],
        ),
        table_box(
            375,
            490,
            "file_subject",
            [
                "FK file_id_alias",
                "FK subject_id",
                "1 row = a file about a subject",
            ],
            GREEN,
            True,
        ),
        table_box(
            730,
            275,
            "file_project",
            [
                "FK file_id_alias",
                "FK project_id",
                "1 row = a file in a project",
            ],
            GREEN,
            True,
        ),
        table_box(
            730,
            490,
            "file",
            [
                "PK file_id_alias",
                "file_id, drs_id, access, size, ...",
                "1 row = one file",
                "(IDC: one DICOM series)",
            ],
            GREEN,
            True,
        ),
        table_box(
            375,
            630,
            "source",
            [
                "source, version, extraction_date",
                "1 row = a commons (or CDA) release",
            ],
            GRAY,
        ),
        # subject to its three record tables
        line([(375, 290), (320, 290), (320, 140), (270, 140)], False),
        text(362, 283, "1", 12, bold=True),
        text(292, 133, "0..*", 12, bold=True),
        line([(375, 310), (270, 310)], False),
        text(362, 303, "1", 12, bold=True),
        text(292, 303, "0..*", 12, bold=True),
        line([(375, 340), (320, 340), (320, 480), (270, 480)], False),
        text(362, 355, "1", 12, bold=True),
        text(292, 473, "1..*", 12, bold=True),
        # link tables
        rel((500, 260), (500, 145), "1", "1..*", (512, 252), (520, 162)),
        rel((625, 100), (730, 100), "0..*", "1", (645, 92), (718, 92)),
        rel((500, 362), (500, 490), "1", "0..*", (512, 379), (520, 482)),
        rel((625, 530), (730, 530), "0..*", "1", (645, 522), (718, 522)),
        rel((855, 162), (855, 275), "1", "0..*", (867, 179), (875, 267)),
        rel((855, 360), (855, 490), "1..*", "1", (875, 377), (867, 482)),
        legend(
            20,
            725,
            [
                (ORANGE, False, "center of the model"),
                (BLUE, False, "loaded by default"),
                (GREEN, True, "only with files = TRUE"),
                (GRAY, False, "no links"),
            ],
        ),
        text(
            20,
            765,
            "PK: primary key (unique in its table). FK: foreign key "
            "(points to a PK). Line ends: 1 = exactly one, 0..* = any "
            "number, 1..* = one or more.",
            12,
            "start",
        ),
    ]
    write(
        "cda-tables.svg",
        1000,
        780,
        "Entity-relationship diagram of the ten CancerDataAggregator tables",
        body,
    )


def workflow():
    body = [
        text(160, 30, "1. Find (this package)", 15, bold=True),
        text(510, 30, "2. Fetch (per commons)", 15, bold=True),
        text(850, 30, "3. Analyze", 15, bold=True),
        box(
            30,
            45,
            260,
            430,
            GREEN,
            "CancerDataAggregator",
            [
                "CDA snapshot on your computer",
            ],
        ),
    ]
    for i, s in enumerate(
        [
            "Which subjects have",
            "the data I need?",
            "",
            "What are they called",
            "at each commons?",
            "(subject_upstream)",
            "",
            "Which files are theirs,",
            "and are they open?",
            "(cda_files)",
        ]
    ):
        body.append(text(160, 150 + 22 * i, s, 13))
    lanes = [
        ("GDC: genomics", "GenomicDataCommons, TCGAbiolinks"),
        ("PDC: proteomics", "PDC GraphQL API, CPTACdata"),
        ("IDC: images", "idc-index (Python), public buckets"),
        ("GC: everything else", "DRS identifiers; HTAN for HTAN"),
        ("ICDC and CTDC", "portals and DRS identifiers"),
    ]
    for i, (name, tools) in enumerate(lanes):
        y = 45 + 88 * i
        body.append(box(370, y, 290, 76, BLUE, name, [tools], size=12))
        body.append(line([(290, y + 38), (368, y + 38)]))
        body.append(line([(660, y + 38), (718, y + 38)]))
    body += [
        box(
            720,
            45,
            260,
            430,
            ORANGE,
            "R and Bioconductor",
            [
                "objects and methods",
            ],
        ),
    ]
    for i, s in enumerate(
        [
            "SummarizedExperiment",
            "MultiAssayExperiment",
            "SingleCellExperiment",
            "",
            "differential expression,",
            "survival, plots, ...",
        ]
    ):
        body.append(text(850, 180 + 22 * i, s, 13))
    body.append(
        legend(
            30,
            495,
            [
                (GREEN, False, "find subjects and identifiers"),
                (BLUE, False, "download the data"),
                (ORANGE, False, "analyze it"),
            ],
        )
    )
    write(
        "cda-workflow.svg",
        1010,
        525,
        "CDA finds subjects and identifiers; other tools fetch and analyze",
        body,
    )


who_is_who()
er()
workflow()
