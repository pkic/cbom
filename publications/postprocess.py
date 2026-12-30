"""Applies the house layout to a .docx that pandoc has built.

pandoc writes its own paragraph styles (BodyText, FirstParagraph, Compact)
and its own table style. This script maps them onto the styles that the
publications use: Normal paragraphs, ListParagraph for list items, and
TableGrid tables with a shaded header row that repeats on each page.
Column widths come from the Markdown separator rows.

It also makes the build reproducible. Every zip entry gets a fixed timestamp,
and the document's created and modified dates are set to the date given with
--date (build.sh passes the date of the last commit that changed the source).
Building the same source twice therefore gives byte-identical files, and git
shows a Word file as changed only when its source changed.

Usage: python3 publications/postprocess.py FILE.docx [--date YYYY-MM-DDTHH:MM:SSZ]
"""
import re, sys, zipfile, shutil, tempfile

TEXT_WIDTH = 9360  # twentieths of a point: page width less both margins
LANDSCAPE_WIDTH = 12960
MARK = r"<w:p><w:r><w:t>@@%s@@</w:t></w:r></w:p>"

def fix_tables(x, width=TEXT_WIDTH):
    def one(m):
        t = m.group(0)
        grid = [float(v) for v in re.findall(r'<w:gridCol w:w="([\d.]+)"', t)]
        if not grid:
            ncols = len(re.findall(r"<w:tc>", re.search(r"<w:tr[ >].*?</w:tr>", t, re.S).group(0)))
            grid = [1.0] * ncols
        dxa = [round(width * g / sum(grid)) for g in grid]
        t = re.sub(r"<w:tblPr>.*?</w:tblPr>",
                   '<w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="0" w:type="auto"/>'
                   '<w:tblLayout w:type="fixed"/><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" '
                   'w:firstColumn="0" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr>', t, count=1, flags=re.S)
        t = re.sub(r"<w:tblGrid>.*?</w:tblGrid>",
                   "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{d}"/>' for d in dxa) + "</w:tblGrid>", t, count=1, flags=re.S)
        # The long rows of a landscape table stay on one page
        keep = "<w:trPr><w:cantSplit/></w:trPr>" if width == LANDSCAPE_WIDTH else ""
        rows = re.findall(r"<w:tr[ >].*?</w:tr>", t, re.S)
        for ri, row in enumerate(rows):
            # pandoc 3 marks a header row with tblHeader, older versions with cnfStyle
            header = ri == 0 and ("cnfStyle" in row or "tblHeader" in row)
            new = re.sub(r"<w:trPr>.*?</w:trPr>", "<w:trPr><w:tblHeader/></w:trPr>" if header else "", row, flags=re.S)
            if keep and not header:
                new = re.sub(r"^<w:tr[^>]*>", lambda m: m.group(0) + keep, new)
            ci = iter(range(10**6))
            def cell(cm):
                i = next(ci)
                w = dxa[i] if i < len(dxa) else dxa[-1]
                shd = '<w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/>' if header else ""
                return f'<w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{shd}</w:tcPr>'
            # pandoc 3 writes an empty element where a cell has no properties
            new = re.sub(r"<w:tcPr ?/>|<w:tcPr>.*?</w:tcPr>", cell, new, flags=re.S)
            t = t.replace(row, new, 1)
        return t
    return re.sub(r"<w:tbl>.*?</w:tbl>", one, x, flags=re.S)

def fix_sections(x):
    """Turn the pages between the marks of links.lua to landscape, with tables as wide as the page allows."""
    page = re.search(r"<w:sectPr>.*?</w:sectPr>(?=\s*</w:body>)", x, re.S).group(0)
    w, h = re.search(r'<w:pgSz w:w="(\d+)" w:h="(\d+)" ?/>', page).groups()
    wide = re.sub(r"<w:pgSz [^>]*>", f'<w:pgSz w:w="{h}" w:h="{w}" w:orient="landscape" />', page)
    end = lambda section: f"<w:p><w:pPr>{section}</w:pPr></w:p>"
    parts = re.split(MARK % "landscape", x)
    out = fix_tables(parts[0])
    for part in parts[1:]:
        inside, after = re.split(MARK % "portrait", part)
        out += end(page) + fix_tables(inside, LANDSCAPE_WIDTH) + end(wide) + fix_tables(after)
    return out

def fix_code(x):
    # Code blocks: pandoc's SourceCode paragraph becomes the Code style,
    # with plain runs inside, as in the originals.
    def block(m):
        p = m.group(0).replace('<w:pStyle w:val="SourceCode" />', '<w:pStyle w:val="Code"/>')
        return re.sub(r'<w:rPr><w:rStyle w:val="VerbatimChar" ?/></w:rPr>', "", p)
    x = re.sub(r'<w:p>(?:(?!</w:p>).)*?<w:pStyle w:val="SourceCode" ?/>.*?</w:p>', block, x, flags=re.S)
    # Inline code: VerbatimChar becomes the Code Char style.
    return re.sub(r'<w:rStyle w:val="VerbatimChar" ?/>', '<w:rStyle w:val="CodeChar"/>', x)

def fix_paragraphs(x):
    x = re.sub(r'<w:pStyle w:val="(?:BodyText|FirstParagraph|Compact)" ?/>', "", x)
    x = re.sub(r'<w:jc w:val="left" ?/>', "", x)
    # List items: give them the ListParagraph style, as in the originals.
    x = re.sub(r"<w:pPr>(<w:numPr>)", r'<w:pPr><w:pStyle w:val="ListParagraph"/>\1', x)
    return x

path = sys.argv[1]
date = sys.argv[sys.argv.index("--date") + 1] if "--date" in sys.argv else None
z = zipfile.ZipFile(path)
x = z.read("word/document.xml").decode("utf8")
x = fix_paragraphs(fix_code(fix_sections(x)))
tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".docx").name
with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as out:
    for item in z.infolist():
        data = x.encode("utf8") if item.filename == "word/document.xml" else z.read(item.filename)
        if item.filename == "docProps/core.xml" and date:
            core = data.decode("utf8")
            core = re.sub(r"(<dcterms:(?:created|modified)[^>]*>)[^<]*(</dcterms:(?:created|modified)>)",
                          lambda m: m.group(1) + date + m.group(2), core)
            data = core.encode("utf8")
        info = zipfile.ZipInfo(item.filename, date_time=(1980, 1, 1, 0, 0, 0))
        info.compress_type = item.compress_type
        info.external_attr = item.external_attr
        out.writestr(info, data)
z.close()
shutil.move(tmp, path)
