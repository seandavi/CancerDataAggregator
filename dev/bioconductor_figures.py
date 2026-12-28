"""Draw the diagrams of vignettes/bioconductor.qmd.

    python3 dev/bioconductor_figures.py
"""

from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "vignettes" / "figures"

INK = "#1a1a1a"
CDA = ("#e8f1fa", "#0072b2")  # fill, stroke
COMMONS = ("#fdf0e1", "#b35900")
BIOC = ("#f2f2f2", "#444444")
TUMOR = ("#fbe3d6", "#d55e00")
NORMAL = ("#dcecf7", "#0072b2")


def text(x, y, content, size=14, bold=False, anchor="start"):
    weight = ' font-weight="bold"' if bold else ""
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}"'
        f"{weight}>{escape(content)}</text>"
    )


def box(x, y, w, h, colors, title="", lines=(), dashed=False, size=13):
    dash = ' stroke-dasharray="7 4"' if dashed else ""
    out = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
        f'fill="{colors[0]}" stroke="{colors[1]}" stroke-width="2"{dash}/>'
    ]
    if title:
        out.append(text(x + 12, y + 22, title, 15, bold=True))
    for i, line in enumerate(lines):
        out.append(text(x + 12, y + 43 + 18 * i, line, size))
    return "".join(out)


def arrow(*points, dashed=False):
    dash = ' stroke-dasharray="7 4"' if dashed else ""
    path = " L ".join(f"{x} {y}" for x, y in points)
    return (
        f'<path d="M {path}" fill="none" stroke="{INK}" stroke-width="1.8"'
        f'{dash} marker-end="url(#head)"/>'
    )


def svg(name, width, height, label, body):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
        f'height="{height}" viewBox="0 0 {width} {height}" role="img" '
        f'font-family="Helvetica, Arial, sans-serif" fill="{INK}">'
        f"<title>{escape(label)}</title>"
        '<defs><marker id="head" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto">'
        f'<path d="M 0 0 L 10 5 L 0 10 z" fill="{INK}"/></marker></defs>'
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>'
        + "".join(body)
        + "</svg>\n"
    )


def mapping():
    body = [
        text(20, 28, "CDA tables (descriptions)", 16, bold=True),
        text(375, 28, "Source commons", 16, bold=True),
        text(690, 28, "MultiAssayExperiment", 16, bold=True),
        box(20, 45, 270, 58, CDA, "subject", ["one row per subject"]),
        box(20, 113, 270, 58, CDA, "observation", ["many rows per subject"]),
        box(20, 181, 270, 58, CDA, "subject_upstream", ["IDs at each commons"]),
        box(20, 280, 270, 76, CDA, "file + file_subject",
            ["many files per subject", "file_id, tumor_vs_normal"]),
        box(20, 366, 270, 58, CDA, "project", ["study ID: PDC000127"]),
        box(20, 450, 270, 58, CDA, "source", ["version of each commons"]),
        box(375, 208, 230, 76, COMMONS, "sample records",
            ["sample and aliquot IDs", "(CDA has no sample table)"]),
        box(375, 318, 230, 76, COMMONS, "data files",
            ["GDC: STAR read counts", "PDC: protein ratios"]),
        box(690, 45, 250, 125, BIOC, "colData",
            ["one row per patient", "diagnosis, stage, age, ...",
             "row name = subject_id"]),
        box(690, 195, 250, 76, BIOC, "sampleMap",
            ["one row per experiment column", "assay, primary, colname"]),
        box(690, 300, 250, 112, BIOC, "experiments",
            ["RNA: assays counts, tpm", "protein: assay log2_ratio",
             "rows: genes; columns: samples"]),
        box(690, 450, 250, 76, BIOC, "metadata",
            ["CDA release, commons", "versions, data provenance"]),
        arrow((290, 74), (688, 74)),
        arrow((290, 142), (688, 110)),
        arrow((290, 210), (688, 150)),
        text(480, 66, "join", 13, anchor="middle"),
        text(480, 118, "collapse to one row", 13, anchor="middle"),
        text(480, 175, "identifiers", 13, anchor="middle"),
        arrow((815, 170), (815, 193)),
        text(825, 187, "primary", 13),
        arrow((290, 325), (373, 340)),
        text(331, 322, "file_id", 13, anchor="middle"),
        arrow((290, 395), (373, 375)),
        text(331, 404, "study ID", 13, anchor="middle"),
        arrow((605, 246), (688, 246), dashed=True),
        text(646, 238, "colname", 13, anchor="middle"),
        arrow((605, 356), (688, 356), dashed=True),
        arrow((290, 479), (688, 479)),
        arrow((490, 318), (490, 286), dashed=True),
        text(500, 306, "made from", 13),
        # Legend
        arrow((20, 555), (70, 555)),
        text(80, 560, "comes from CDA"),
        arrow((240, 555), (290, 555), dashed=True),
        text(300, 560, "comes from the source commons"),
        box(560, 545, 20, 20, CDA),
        text(588, 560, "CDA table"),
        box(690, 545, 20, 20, COMMONS),
        text(718, 560, "commons"),
        box(805, 545, 20, 20, BIOC),
        text(833, 560, "R object"),
    ]
    svg(
        "cda-to-bioc.svg", 960, 585,
        "How CDA tables and source commons data fill a MultiAssayExperiment",
        body,
    )


def links():
    body = [
        text(20, 30, "colData: one row per patient", 16, bold=True),
        box(20, 45, 860, 50, BIOC),
        text(34, 76, "CPTAC.C3L-00004", 15),
        text(220, 76, "Stage III", 15),
        text(340, 76, "male", 15),
        text(440, 76, "...", 15),
        text(20, 138, "sampleMap: one row per experiment column", 16, bold=True),
        text(610, 138, "experiments: columns", 16, bold=True),
        arrow((250, 95), (250, 116)),
    ]
    for x, name in zip((34, 150, 340), ("assay", "primary", "colname")):
        body.append(text(x, 166, name, 13, bold=True))
    rows = [
        ("RNA", "C3L-00004-01", "tumor", TUMOR, 176),
        ("RNA", "C3L-00004-06", "normal", NORMAL, 210),
        ("protein", "CPT0001540009", "tumor", TUMOR, 264),
        ("protein", "CPT0001550001", "normal", NORMAL, 298),
    ]
    for assay, column, kind, colors, y in rows:
        body.append(box(20, y, 470, 28, colors))
        for x, value in zip(
            (34, 150, 340), (assay, "CPTAC.C3L-00004", column)
        ):
            body.append(text(x, y + 19, value))
        body.append(arrow((490, y + 14), (608, y + 14)))
        body.append(box(610, y, 180, 28, colors))
        body.append(text(622, y + 19, column))
        body.append(text(778, y + 19, kind, 13, anchor="end"))
    body += [
        text(805, 209, "RNA", 14, bold=True),
        text(805, 297, "protein", 14, bold=True),
        # Legend
        box(20, 350, 20, 20, TUMOR),
        text(48, 365, "tumor sample"),
        box(170, 350, 20, 20, NORMAL),
        text(198, 365, "normal sample"),
        arrow((330, 360), (380, 360)),
        text(390, 365, "points to"),
    ]
    svg(
        "mae-links.svg", 900, 385,
        "The sampleMap ties four experiment columns to one patient in colData",
        body,
    )


if __name__ == "__main__":
    mapping()
    links()
