"""Build columbia/index.html from tools/page.template.html.

The tables that must read without JavaScript (schools, revenue, assumptions) are
generated here from the data below, so every figure lives in one place.
Run from the repository root:  python tools/build-page.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "tools" / "page.template.html"
OUT = ROOT / "columbia" / "index.html"

# ---------------------------------------------------------------- schools
# Fall 2025 census, Columbia OPIR. name, total, undergraduate, master's, doctoral
# (incl. professional doctorates), research hypothesis, clinical hypothesis, professional degree
SCHOOLS = [
    ("Columbia College", 5042, 4997, 0, 0, None, None, None),
    ("Engineering and Applied Science", 6894, 1911, 4003, 909, "High", None, None),
    ("General Studies", 2878, 2581, 0, 0, None, None, None),
    ("Architecture, Planning and Preservation", 779, 0, 715, 47, None, None, None),
    ("School of the Arts", 801, 0, 801, 0, None, None, None),
    ("Business", 2797, 0, 2654, 106, None, None, None),
    ("Climate", 224, 0, 224, 0, "High", None, None),
    ("Graduate School of Arts and Sciences", 3609, 0, 2044, 1475, "High", None, None),
    ("International and Public Affairs", 1462, 0, 1434, 28, None, None, None),
    ("Journalism", 252, 0, 215, 24, None, None, None),
    ("Law", 1761, 0, 320, 1378, None, None, "JD"),
    ("Professional Studies", 3820, 0, 3349, 0, None, None, None),
    ("Social Work", 1133, 0, 1104, 24, "Medium", None, None),
    ("Vagelos Physicians and Surgeons", 1813, 0, 202, 1209, "High", "High", "MD"),
    ("Dental Medicine", 457, 0, 28, 373, "Medium", "Medium", "DDS"),
    ("Nursing", 770, 0, 271, 362, "Medium", "Low", None),
    ("Mailman Public Health", 1437, 0, 1291, 145, "High", None, None),
]

def schools_html():
    rows = sorted(SCHOOLS, key=lambda s: -s[1])
    biggest = max(s[1] for s in SCHOOLS)
    out = []
    for name, tot, ug, ms, doc, res, clin, prof in rows:
        oth = tot - ug - ms - doc
        assert oth >= 0, name
        share = ms / tot
        tags = []
        if share > 0.5:
            tags.append('<span class="stag ms">Master&rsquo;s over 50%</span>')
        if res:
            tags.append(f'<span class="stag">Federal research: {res} (hypothesis)</span>')
        if clin:
            tags.append(f'<span class="stag">Clinical: {clin} (hypothesis)</span>')
        if prof:
            tags.append(f'<span class="stag">Professional degree: {prof}</span>')
        if not res and not clin:
            tags.append('<span class="stag un">Research and clinical: unassessed</span>')
        segs = "".join(
            f'<i class="{c}" style="flex:{v}" title="{t}: {v:,}"></i>'
            for c, v, t in (("c-ug", ug, "Undergraduate"), ("c-ms", ms, "Master's"),
                            ("c-doc", doc, "Doctoral"), ("c-oth", oth, "Other")) if v)
        label = (f"{name}: {tot:,} students; {ug:,} undergraduate, {ms:,} master's, "
                 f"{doc:,} doctoral, {oth:,} other; {round(share*100)}% master's")
        out.append(
            f'        <div class="srow" data-total="{tot}" data-ms="{share:.4f}">'
            f'<div class="nm">{name}</div>'
            f'<div class="sbar" role="img" aria-label="{label}" style="width:{tot/biggest*100:.2f}%">{segs}</div>'
            f'<div class="tot">{tot:,}<small>students</small></div>'
            f'<div class="stags">{"".join(tags)}</div></div>')
    over_half = sum(1 for s in SCHOOLS if s[3] / s[1] > 0.5)
    assert over_half == 11, over_half          # the page says "Eleven of seventeen"
    assert len(SCHOOLS) == 17
    assert sum(s[3] for s in SCHOOLS) == 18655  # master's total used in the model notes
    return "\n".join(out)

# ---------------------------------------------------------------- revenue
# FY26 consolidated statement of activities, operating revenues and support, $ thousands
REVENUE = [
    ("Patient care", 2016819, "#B9871A"),
    ("Tuition and fees, net of aid", 1681085, "#6E55A3"),
    ("Government grants and contracts", 1098982, "#2F5EA8"),
    ("Investment income and gains utilized", 938844, "#5B6B76"),
    ("Private gifts, grants and contracts", 651261, "#23818E"),
    ("Other educational and research activities", 267076, "#9DB9E2"),
    ("Auxiliary enterprises", 263913, "#B8C2C9"),
]
REVENUE_TOTAL = 6917980

def revenue_html():
    total = sum(v for _, v, _ in REVENUE)
    assert total == REVENUE_TOTAL, total       # the reconciliation check
    bar = "\n".join(f'        <i style="flex:{v};background:{c}" title="{n}"></i>' for n, v, c in REVENUE)
    rows = [f'          <tr><td class="sw"><i style="background:{c}"></i></td><td>{n}</td>'
            f'<td class="v">{v/1000:,.1f}</td><td class="v">{v/total*100:.1f}%</td></tr>'
            for n, v, c in REVENUE]
    rows.append(f'          <tr><td class="sw"></td><td><b>Total operating revenues and support</b></td>'
                f'<td class="v">{total/1000:,.1f}</td><td class="v">100%</td></tr>')
    return bar, "\n".join(rows)

# ---------------------------------------------------------------- assumptions
A, P, X = ("a", "Audited FY26"), ("p", "Published"), ("x", "Assumption")
ASSUME = [
    ("Consolidated operating result", "$259.2M", A, "FY26, change in net assets from operating activities: $141.7M without and $117.5M with donor restrictions. Not the same as funds available for a decision."),
    ("Government grants and contracts", "$1,099.0M", A, "FY26 statement of activities; $1,313.7M in FY25."),
    ("Federal indirect cost recoveries", "$293.0M", A, "FY26, included in government grants and contracts; $341.0M in FY25. Federal indirect recoveries divided by all government grants and contracts (26.7%), used here as a proxy. Tested from 22% to 30%."),
    ("Negotiated research rate", "64.5%", P, "F&amp;A rate agreement, 2026, on-campus research."),
    ("Direct costs left stranded when awards end", "10%", X, "Bridge funding and commitments the University absorbs. Tested from 5% to 15%."),
    ("Awards exposed to an NIH-type rate cap", "50%", X, "Informed by about $503M of FY2025 NIH funding to Columbia health sciences. Tested from 35% to 65%."),
    ("Master&rsquo;s share of net tuition", "$935M", X, "About 55% of FY26 net tuition of $1,681.1M, weighted by 18,655 master&rsquo;s students in fall 2025."),
    ("Domestic share of master&rsquo;s tuition", "50%", X, "From ISSO and OPIR totals. Tested from 40% to 60%."),
    ("Domestic master&rsquo;s students borrowing above the caps", "35%", X, "The single most important number to replace with Columbia data. Tested from 20% to 50%."),
    ("International graduate students", "11,550", P, "ISSO Annual Report 2025&ndash;2026, enrolled in fall 2025."),
    ("Net tuition per international graduate student", "$55K", X, "After institutional aid. Tested from $45K to $65K."),
    ("Entering share of a year&rsquo;s enrollment", "50%", X, "Typical of one- and two-year master&rsquo;s programs. Sets the first-year effect of a decline in new students. Tested from 35% to 65%."),
    ("Patient care revenue", "$2,016.8M", A, "FY26 statement of activities."),
    ("Endowment market value", "$17.9B", A, "June 30, 2026."),
    ("Spending rule", "4.5%", A, "40% of 4.5% of market value twelve months before the year begins, plus 60% of prior-year spending grown by inflation. A return shock reaches payout through the 40% term first; &ldquo;fully phased in&rdquo; applies all of it."),
    ("Endowment excise tax", "1.4%", P, "On net investment income, effective July 1, 2026. A 4% tier is modeled only as a scenario."),
    ("AI change in master&rsquo;s demand", "0%", X, "Scenario only. Applied to master&rsquo;s net tuition ($935M) through entering classes. No estimate exists; the range shows the size of the question."),
    ("Taxable net investment income", "$1.0B", X, "Sets the cost of a higher tax tier. Tested from $0.7B to $1.3B."),
]

def assume_html():
    return "\n".join(
        f'      <tr><td>{i}</td><td class="v">{v}</td><td><span class="st {s[0]}">{s[1]}</span></td><td>{b}</td></tr>'
        for i, v, s, b in ASSUME)

def main():
    html = TEMPLATE.read_text(encoding="utf-8")
    bar, rows = revenue_html()
    for key, val in (("SCHOOLS", schools_html()), ("REVBAR", bar), ("REVROWS", rows), ("ASSUME", assume_html())):
        tag = f"<!--{key}-->"
        assert html.count(tag) == 1, key
        html = html.replace(tag, val)
    for bad in ("—", "&mdash;"):
        assert bad not in html, "em dash found"
    OUT.write_text(html, encoding="utf-8", newline="\n")
    print("wrote", OUT, len(html), "bytes")

if __name__ == "__main__":
    main()
