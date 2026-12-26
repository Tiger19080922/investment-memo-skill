#!/usr/bin/env python3
"""Memo markdown -> Word, with cards, timelines and call boxes. Needs python-docx.  build_docx.py MEMO.md OUT.docx
Plain markdown: # title, ## section, ### sub-head, lists, tables, **bold**, *italic*, [text](url), ![caption](image.png)
Blocks, each closed by a line of ::: alone:
  :::stats     value | LABEL                         headline numbers
  :::timeline  date | title | text                   company history
  :::summary   Q1 | question   then   1.1 | sub-question | answer
  :::two       HEADING | text                        two cards side by side (exactly two lines)
  :::call From the call · role · date                shaded box, for what someone told us
  :::box                                             outlined box, for the key judgement
Usage: build_docx.py MEMO.md OUT.docx [ledger.jsonl] [--tags]
Evidence tags such as [FACT: LinkedIn; F12] become numbered notes, linked through the ledger. --tags prints the tags themselves, for a review copy."""
import json, os, re, sys
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
if len(sys.argv) < 3: sys.exit(__doc__)
SRC, OUT = sys.argv[1:3]; BASE = os.path.dirname(os.path.abspath(SRC)); W = 6.7
INK, BLUE, GREY, PALE = RGBColor(0x0B, 0x1F, 0x3F), RGBColor(0x1A, 0x56, 0xDB), RGBColor(0x66, 0x6F, 0x7C), "EDF2FE"
SERIF, SANS = "Georgia", "Lato"
d = Document(); s = d.sections[0]; s.page_width, s.page_height = Inches(8.5), Inches(11)
s.left_margin = s.right_margin = Inches(.9); s.top_margin = s.bottom_margin = Inches(.85)


def font(st, name, size, color=None, bold=None):
    st.font.name = name; st.font.size = Pt(size); rf = st.element.get_or_add_rPr().get_or_add_rFonts()
    for k in list(rf.attrib):
        if "Theme" in k: del rf.attrib[k]
    for k in ("ascii", "hAnsi", "eastAsia", "cs"): rf.set(qn("w:" + k), name)
    if color is not None: st.font.color.rgb = color
    if bold is not None: st.font.bold = bold


n = d.styles["Normal"]; font(n, SANS, 10.5); n.paragraph_format.space_after = Pt(7); n.paragraph_format.line_spacing = 1.2
for nm, f, z, c, b, bf, af in (("Title", SERIF, 27, INK, False, 0, 4), ("Heading 1", SERIF, 18, INK, False, 20, 7), ("Heading 2", SANS, 12, BLUE, True, 12, 3), ("Heading 3", SANS, 10.5, INK, True, 8, 2)):
    st = d.styles[nm]; font(st, f, z, c, b); st.paragraph_format.space_before = Pt(bf); st.paragraph_format.space_after = Pt(af); st.paragraph_format.keep_with_next = True
for e in d.styles["Title"].element.iter(qn("w:pBdr")): e.getparent().remove(e); break
TOK = re.compile(r"(\*\*.+?\*\*|(?<!\*)\*[^*\n]+?\*(?!\*)|\[[^\]]+\]\(https?://[^)\s]+\)|\[(?:FACT|REPORTED|COMPANY|CALL|INFERENCE|ASSUMPTION|CONTRADICTED|NOT FOUND)\b[^\]]*\])")


SHOW, NOTES, LED = "--tags" in sys.argv, [], {}
for f in sys.argv[3:]:
    if f.endswith(".jsonl"): LED = {r["id"]: r for r in map(json.loads, filter(str.strip, open(f)))}
WORD = {"COMPANY": "company statement", "CALL": "call", "INFERENCE": "author's judgement", "ASSUMPTION": "author's assumption", "CONTRADICTED": "sources differ", "NOT FOUND": "not published"}


def note(x):
    if x not in NOTES: NOTES.append(x)
    return str(NOTES.index(x) + 1)


def note_text(x):
    st = re.match(r"\[(NOT FOUND|[A-Z]+)", x).group(1); body = x[1 + len(st):-1].lstrip(": "); ids = re.findall(r"\bF\d+\b", body)
    body = re.sub(r"[;,]?\s*\bF\d+\b", "", body).strip(" ;,"); links = [f"[{LED[i].get('source') or 'source'}]({LED[i]['url']})" for i in ids if LED.get(i, {}).get("url", "").startswith("http")]
    return ". ".join(t if t.startswith("[") else t[0].upper() + t[1:] for t in ("; ".join(links) or body, WORD.get(st, "")) if t).rstrip(".") + "."


def runs(p, t, size=None, color=None, bold=None, italic=None):
    for x in TOK.split(t):
        if not x: continue
        if x.startswith("**") and x.endswith("**") and len(x) > 4: runs(p, x[2:-2], size, color, True, italic); continue
        m = re.fullmatch(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", x)
        if m:
            h = OxmlElement("w:hyperlink"); h.set(qn("r:id"), p.part.relate_to(m.group(2), RT.HYPERLINK, is_external=True))
            r = p.add_run(m.group(1)); r.font.color.rgb = BLUE; r.font.size = Pt(size) if size else None; r.bold = bold; h.append(r._r); p._p.append(h); continue
        if x.startswith("*") and x.endswith("*") and len(x) > 2: runs(p, x[1:-1], size, color, bold, True); continue
        tag = TOK.fullmatch(x) and x.startswith("["); r = p.add_run(x); r.bold = False if tag else bold; r.italic = italic
        if tag and SHOW: r.font.size = Pt(8); r.font.color.rgb = GREY
        elif tag: r.text = note(x); r.font.superscript = True; r.font.color.rgb = BLUE
        else:
            if size: r.font.size = Pt(size)
            if color is not None: r.font.color.rgb = color
    return p


def shade(c, h):
    x = OxmlElement("w:shd"); x.set(qn("w:val"), "clear"); x.set(qn("w:color"), "auto"); x.set(qn("w:fill"), h); c._tc.get_or_add_tcPr().append(x)


def edges(c, **k):
    b = OxmlElement("w:tcBorders")
    for e in ("top", "left", "bottom", "right"):
        if e in k:
            x = OxmlElement("w:" + e); z, col = k[e]; x.set(qn("w:val"), "single" if z else "nil"); x.set(qn("w:sz"), str(z)); x.set(qn("w:color"), col); b.append(x)
    c._tc.get_or_add_tcPr().append(b)


def table(r, widths, split=False):
    t = d.add_table(r, len(widths)); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    m = OxmlElement("w:tblCellMar")
    for e, v in (("top", 70), ("left", 110), ("bottom", 70), ("right", 110)):
        x = OxmlElement("w:" + e); x.set(qn("w:w"), str(v)); x.set(qn("w:type"), "dxa"); m.append(x)
    t._tbl.tblPr.append(m)
    for i, w in enumerate(widths): t.columns[i].width = Inches(w)
    for row in t.rows:
        for i, w in enumerate(widths): row.cells[i].width = Inches(w)
        if not split: row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    return t


def together(t, most=12):
    """Keep a short table on one page: each row stays with the next one."""
    if len(t.rows) <= most:
        for row in t.rows[:-1]:
            for c in row.cells:
                for p in c.paragraphs: p.paragraph_format.keep_with_next = True


def put(c, t, first=True, after=0, **k):
    p = c.paragraphs[0] if first else c.add_paragraph(); p.paragraph_format.space_after = Pt(after); runs(p, t, **k); return p


def gap(): p = d.add_paragraph(); p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = Pt(8)
def cells(l): return [x.strip().replace("\\|", "|") for x in re.split(r"(?<!\\)\|", l.strip().strip("|"))]


def grid(rows):
    head, body = rows[0], rows[1:]; k = len(head); body = [(r + [""] * k)[:k] for r in body]
    ln = [max(8, min(60, max(len(re.sub(r"\]\([^)]*\)|[*\[]", "", r[i])) for r in [head] + body))) for i in range(k)]
    word = [max([len(w) for r in [head] + body for w in re.sub(r"\]\([^)]*\)|[*\[]", "", r[i]).split()] + [3]) for i in range(k)]
    size = 9.5 if k <= 6 else 8.5; need = [min(2.2, w * .075 + .2) for w in word]; spare = max(0, W - sum(need)); wd = [a + spare * b / sum(ln) for a, b in zip(need, ln)]
    if sum(wd) > W: wd = [x * W / sum(wd) for x in wd]
    t = table(1 + len(body), wd); hd = OxmlElement("w:tblHeader"); t.rows[0]._tr.get_or_add_trPr().append(hd)
    for i, h in enumerate(head): shade(t.rows[0].cells[i], "0B1F3F"); put(t.rows[0].cells[i], h, size=size, color=RGBColor(255, 255, 255), bold=True)
    for r, row in zip(t.rows[1:], body):
        for i, v in enumerate(row): put(r.cells[i], v, size=size); edges(r.cells[i], bottom=(4, "C9D2DE"))
    together(t); gap()


def block(kind, arg, L):
    L = [x for x in L if x.strip()]; R = [cells(x) for x in L]
    if kind == "stats":
        t = table(2, [W / len(R)] * len(R))
        for i, r in enumerate(R):
            for j, (z, f, c, b) in enumerate(((17, SERIF, BLUE, False), (8, SANS, GREY, True))):
                p = put(t.rows[j].cells[i], r[j], size=z, color=c, bold=b); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for q in p.runs: q.font.name = f
    elif kind == "timeline":
        t = table(len(R), [1.3, W - 1.3])
        for row, r in zip(t.rows, R):
            p = put(row.cells[0], r[0], size=11.5, color=BLUE); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            for q in p.runs: q.font.name = SERIF
            edges(row.cells[0], right=(18, "0B1F3F")); put(row.cells[1], r[1], bold=True, color=INK)
            if len(r) > 2: put(row.cells[1], r[2], first=False)
        together(t)
    elif kind == "summary":
        t = table(len([r for r in R if not re.match(r"Q\d", r[0])]), [1.15, 1.75, W - 2.9]); i, st, q = 0, 0, None
        def close(a, b, q):
            if q is None or b <= a: return
            c = t.cell(a, 0).merge(t.cell(b - 1, 0)); shade(c, PALE); edges(c, bottom=(12, "9AA7BA"))
            p = put(c, q[0], size=16, color=INK); p.runs[0].font.name = SERIF
            p = put(c, q[1], first=False, size=9.5, color=INK)
            for x in p.runs: x.font.name = SERIF
        for r in R:
            if re.match(r"Q\d", r[0]): close(st, i, q); st, q = i, r; continue
            a, b = t.rows[i].cells[1:3]; p = put(a, r[0] + "  ", bold=True, color=BLUE); runs(p, r[1], bold=True, color=INK); put(b, r[2])
            for c in (a, b): edges(c, bottom=(4, "9AA7BA"))
            i += 1
        close(st, i, q)
    elif kind == "two":
        if len(R) != 2: raise SystemExit(":::two needs exactly two lines")
        t = table(1, [W / 2] * 2)
        for c, r, h in zip(t.rows[0].cells, R, (PALE, "F3F4F6")): shade(c, h); put(c, r[0], size=9.5, color=BLUE, bold=True, after=3); put(c, r[1], first=False)
    elif kind in ("call", "box"):
        t = table(1, [W], split=True); c = t.rows[0].cells[0]; first = True
        if kind == "call": shade(c, PALE); put(c, arg, size=8, color=INK, bold=True, after=3); first = False
        else: edges(c, **{e: (8, "0B1F3F") for e in ("top", "left", "bottom", "right")})
        for x in L: put(c, x, first=first, after=4); first = False
    else: raise SystemExit(f"unknown block :::{kind}")
    gap()


L = open(SRC).read().splitlines(); i, sec, title = 0, 0, "Investment memo"
while i < len(L):
    x = L[i].rstrip()
    if not x.strip() or re.fullmatch(r"-{3,}", x): i += 1; continue
    if x.startswith(":::"):
        m = re.match(r":::\s*(\w+)\s*(.*)", x)
        if not m: raise SystemExit(f"line {i+1}: stray :::")
        j = i + 1
        while j < len(L) and L[j].strip() != ":::": j += 1
        if j == len(L): raise SystemExit(f"line {i+1}: block never closed")
        block(m.group(1), m.group(2), L[i + 1:j]); i = j + 1; continue
    if x.startswith("|"):
        j = i
        while j < len(L) and L[j].startswith("|"): j += 1
        grid([cells(y) for y in L[i:j] if not re.fullmatch(r"[|\s:\-]+", y)]); i = j; continue
    m = re.match(r"(#{1,4}) (.+)", x)
    if m:
        k, t = len(m.group(1)), m.group(2)
        if k == 1: title = t; d.add_paragraph(t, style="Title")
        elif k == 2:
            p = d.add_paragraph(style="Heading 1")
            if t.startswith("Appendix"): p.paragraph_format.page_break_before = t.startswith("Appendix A")
            elif not re.match(r"(Investment )?Summary", t): sec += 1; r = p.add_run(f"{sec}. "); r.font.color.rgb = BLUE
            p.add_run(t)
        else: d.add_paragraph(t, style=f"Heading {k-1}")
        i += 1; continue
    m = re.match(r"!\[(.*?)\]\((.+?)\)$", x)
    if m:
        path = os.path.join(BASE, m.group(2))
        if not os.path.exists(path): raise SystemExit(f"line {i+1}: image not found: {path}")
        p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = True; p.add_run().add_picture(path, width=Inches(6.2))
        runs(d.add_paragraph(), m.group(1), size=9, color=GREY).alignment = WD_ALIGN_PARAGRAPH.CENTER; i += 1; continue
    m = re.match(r"(\s*)([-*]|\d+\.) (.+)", x)
    if m:
        # numbers are typed, not Word-generated, so a new list always restarts at the number written
        p = d.add_paragraph(style="List Bullet" if m.group(2) in "-*" else "Normal"); p.paragraph_format.space_after = Pt(4)
        if m.group(2) not in "-*": p.paragraph_format.left_indent = Inches(.3); p.paragraph_format.first_line_indent = Inches(-.3); p.paragraph_format.tab_stops.add_tab_stop(Inches(.3)); p.add_run(m.group(2) + "\t")
        runs(p, m.group(3)); i += 1; continue
    runs(d.add_paragraph(), x); i += 1
d.core_properties.title = title; d.core_properties.author = ""
f = s.footer.paragraphs[0]; runs(f, title + "\t\t", size=8, color=GREY)
r = f.add_run(); r.font.size = Pt(9)
for k, v in (("begin", None), (None, "PAGE"), ("end", None)):
    e = OxmlElement("w:fldChar" if k else "w:instrText")
    if k: e.set(qn("w:fldCharType"), k)
    else: e.text = v
    r._r.append(e)
if NOTES:
    d.add_heading("Notes", 2)
    for n, x in enumerate(NOTES, 1): runs(d.add_paragraph(), f"{n}. {note_text(x)}", size=9)
d.save(OUT); print("saved", OUT)
