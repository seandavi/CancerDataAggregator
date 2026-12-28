"""Write vignettes/figures/kidney-join.svg: how RNA and protein are matched.

python3 dev/make-kidney-figure.py
"""

from html import escape
from pathlib import Path

OUT = Path(__file__).parents[1] / "vignettes" / "figures" / "kidney-join.svg"
# Okabe-Ito, colorblind safe
CDA, GDC, PDC, RDS = "#009E73", "#0072B2", "#D55E00", "#555555"


def box(x, y, w, h, color, title, lines):
    out = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="white" '
        f'stroke="{color}" stroke-width="2.5"/>',
        f'<text x="{x + w / 2}" y="{y + 22}" text-anchor="middle" '
        f'font-weight="bold" fill="{color}">{escape(title)}</text>',
    ]
    for i, line in enumerate(lines):
        out.append(
            f'<text x="{x + w / 2}" y="{y + 44 + 18 * i}" text-anchor="middle">'
            f"{escape(line)}</text>"
        )
    return out


def arrow(x1, y1, x2, y2, pattern=""):
    dash = f' stroke-dasharray="{pattern}"' if pattern else ""
    return [
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#333" '
        f'stroke-width="2" marker-end="url(#head)"{dash}/>'
    ]


LOOKUP, MATCH = "7 5", "2 4"

parts = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 545" '
    'font-family="sans-serif" font-size="14" fill="#222">',
    '<defs><marker id="head" viewBox="0 0 10 10" refX="9" refY="5" '
    'markerWidth="7" markerHeight="7" orient="auto">'
    '<path d="M0 0L10 5L0 10z" fill="#333"/></marker></defs>',
    '<rect width="760" height="545" fill="white"/>',
    *box(
        180, 15, 400, 90, CDA, "CDA: one record per subject",
        ["subject_id  CPTAC.C3L-00004", "subject_upstream lists the other IDs"],
    ),
    *arrow(280, 105, 190, 150),
    *arrow(480, 105, 570, 150),
    *box(
        30, 150, 320, 72, GDC, "GDC case (genomics)",
        ["case.case_id"],
    ),
    *box(
        410, 150, 320, 72, PDC, "PDC case (proteomics)",
        ["Case.case_id"],
    ),
    *arrow(190, 222, 190, 265, LOOKUP),
    *arrow(570, 222, 570, 265, LOOKUP),
    *box(
        30, 265, 320, 90, GDC, "Sample: tumor or normal",
        ["sample ID  C3L-00004-01", "RNA: STAR counts (no pooled RNA)"],
    ),
    *box(
        410, 265, 320, 90, PDC, "Sample: tumor or normal",
        ["sample ID  C3L-00004-01", "protein: one aliquot, a column of ratios"],
    ),
    *arrow(190, 355, 300, 400, MATCH),
    *arrow(570, 355, 460, 400, MATCH),
    *box(
        180, 400, 400, 72, RDS, "kidney.rds",
        ["samples matched on ID, genes on symbol"],
    ),
    # legend
    *arrow(20, 505, 60, 505),
    '<text x="68" y="510">join with CDA tables</text>',
    *arrow(250, 505, 290, 505, LOOKUP),
    '<text x="298" y="510">look up at the commons</text>',
    *arrow(510, 505, 550, 505, MATCH),
    '<text x="558" y="510">match and assemble in R</text>',
    f'<text x="40" y="534" fill="{CDA}">Green: CDA</text>',
    f'<text x="150" y="534" fill="{GDC}">Blue: GDC</text>',
    f'<text x="250" y="534" fill="{PDC}">Orange: PDC</text>',
    f'<text x="370" y="534" fill="{RDS}">Gray: the file this package ships</text>',
    "</svg>",
]
OUT.parent.mkdir(exist_ok=True)
OUT.write_text("\n".join(parts) + "\n")
