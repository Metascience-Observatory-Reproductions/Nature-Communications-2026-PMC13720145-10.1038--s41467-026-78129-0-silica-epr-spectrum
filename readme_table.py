"""Print the README's "Published vs generated" table (HTML) from compare.csv.

Rows: the first five points, five points around the line centre (point 567) and the last five.
Generated values are shown as printed in the sheet: 6-decimal text rounded half away from zero to
5 decimals (columns A and B) and that value at 5 significant digits (column D).
"""

import csv
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHOW = list(range(1, 6)) + list(range(565, 570)) + list(range(1020, 1025))


def p5(x):
    return Decimal("%.6f" % float(x)).quantize(Decimal("1e-5"), rounding=ROUND_HALF_UP)


def sig5(d):
    return d.quantize(Decimal(1).scaleb(d.adjusted() - 4), rounding=ROUND_HALF_UP)


def plain(d):
    """as Excel shows a number: no trailing zeros"""
    return format(d.normalize(), "f")


def main():
    rows = {int(r["point"]): r for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8"))}
    print("<table>")
    print("<tr><th rowspan=2>point</th><th rowspan=2>rows (A/B, D)</th><th colspan=2>Magnetic field (A)</th>"
          "<th colspan=2>Intensity (B)</th><th colspan=2>Intensity (D)</th></tr>")
    print("<tr><th>published</th><th>generated</th><th>published</th><th>generated</th>"
          "<th>published</th><th>generated</th></tr>")
    prev = None
    for p in SHOW:
        if prev is not None and p != prev + 1:
            print('<tr><td colspan=8 align="center">&#8942;</td></tr>')
        r = rows[p]
        b5 = p5(r["Intensity_generated"])
        cells = [str(p), f"{r['sheet_row_AB']}, {r['sheet_row_CD']}",
                 r["Magnetic field_published"], plain(p5(r["Magnetic field_generated"])),
                 r["Intensity_published"], plain(b5),
                 r["Intensity (column D)_published"], plain(sig5(b5))]
        print("<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>")
        prev = p
    print("</table>")


if __name__ == "__main__":
    main()
