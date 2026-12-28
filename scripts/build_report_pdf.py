import html
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Preformatted,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'docs' / 'report.md'
OUTPUT = ROOT / 'Online_Bookstore_Report.pdf'


def inline(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'`(.+?)`', r'<font face="Courier">\1</font>', text)
    return text


def parse_table(lines):
    rows = []
    for raw in lines:
        line = raw.strip()
        if not (line.startswith('|') and line.endswith('|')):
            continue
        cells = [cell.strip() for cell in line.strip('|').split('|')]
        if all(re.fullmatch(r':?-{2,}:?', cell) for cell in cells if cell):
            continue
        rows.append(cells)
    if not rows:
        return None
    columns = max(len(row) for row in rows)
    rows = [row + [''] * (columns - len(row)) for row in rows]
    max_lengths = [max(len(row[i]) for row in rows) for i in range(columns)]
    weights = [max(4, min(36, length)) for length in max_lengths]
    total_weight = sum(weights)
    available = A4[0] - 2 * 40
    widths = [available * weight / total_weight for weight in weights]
    cell_style = ParagraphStyle(
        'TableCell',
        fontName='Helvetica',
        fontSize=6.6 if columns >= 6 else 7.6,
        leading=8.2 if columns >= 6 else 9.4,
        splitLongWords=1,
        wordWrap='CJK',
    )
    header_style = ParagraphStyle(
        'TableHeader',
        parent=cell_style,
        fontName='Helvetica-Bold',
    )
    data = []
    for row_index, row in enumerate(rows):
        style = header_style if row_index == 0 else cell_style
        data.append([Paragraph(inline(cell), style) for cell in row])
    table = Table(data, colWidths=widths, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e6e9ef')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('GRID', (0, 0), (-1, -1), 0.35, colors.HexColor('#9aa3af')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 3),
        ('RIGHTPADDING', (0, 0), (-1, -1), 3),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ]))
    return table


def build() -> None:
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'ReportTitle',
        parent=styles['Title'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        alignment=1,
        spaceAfter=16,
    )
    h1_style = ParagraphStyle(
        'ReportH1',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        spaceBefore=14,
        spaceAfter=7,
        textColor=colors.HexColor('#1f2937'),
    )
    h2_style = ParagraphStyle(
        'ReportH2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=11.5,
        leading=15,
        spaceBefore=10,
        spaceAfter=5,
        textColor=colors.HexColor('#111827'),
    )
    body_style = ParagraphStyle(
        'ReportBody',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=9.4,
        leading=13,
        spaceAfter=5,
    )
    bullet_style = ParagraphStyle(
        'ReportBullet',
        parent=body_style,
        leftIndent=12,
        bulletIndent=3,
        spaceAfter=3,
    )
    code_style = ParagraphStyle(
        'ReportCode',
        parent=styles['Code'],
        fontName='Courier',
        fontSize=7.8,
        leading=10,
        leftIndent=6,
        rightIndent=6,
        spaceBefore=2,
        spaceAfter=8,
        backColor=colors.HexColor('#f3f4f6'),
    )

    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        leftMargin=40,
        rightMargin=40,
        topMargin=46,
        bottomMargin=44,
        title='Online Bookstore — Test Engineering Project Report',
        author='Hakan Davdav, Mahmut Esat Kocabey',
        subject='Online Bookstore test engineering project report',
    )

    def footer(canvas, document):
        canvas.saveState()
        canvas.setFont('Helvetica', 7.5)
        canvas.setFillColor(colors.HexColor('#4b5563'))
        canvas.drawString(40, 26, 'Online Bookstore — Test Engineering Project Report')
        canvas.drawRightString(A4[0] - 40, 26, f'Page {document.page}')
        canvas.restoreState()

    lines = SOURCE.read_text().splitlines()
    flow = []
    index = 0
    paragraph_buffer = []
    in_code = False
    code_buffer = []

    def flush_paragraph():
        if paragraph_buffer:
            text = ' '.join(part.strip() for part in paragraph_buffer if part.strip())
            if text:
                flow.append(Paragraph(inline(text), body_style))
            paragraph_buffer.clear()

    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        if stripped.startswith('```'):
            flush_paragraph()
            if in_code:
                flow.append(Preformatted('\n'.join(code_buffer), code_style))
                code_buffer.clear()
                in_code = False
            else:
                in_code = True
            index += 1
            continue
        if in_code:
            code_buffer.append(line)
            index += 1
            continue
        if stripped.startswith('|') and stripped.endswith('|'):
            flush_paragraph()
            table_lines = []
            while index < len(lines) and lines[index].strip().startswith('|'):
                table_lines.append(lines[index])
                index += 1
            table = parse_table(table_lines)
            if table is not None:
                flow.append(table)
                flow.append(Spacer(1, 8))
            continue
        if stripped.startswith('# '):
            flush_paragraph()
            flow.append(Paragraph(inline(stripped[2:].strip()), title_style))
        elif stripped.startswith('## '):
            flush_paragraph()
            flow.append(Paragraph(inline(stripped[3:].strip()), h1_style))
        elif stripped.startswith('### '):
            flush_paragraph()
            flow.append(Paragraph(inline(stripped[4:].strip()), h2_style))
        elif stripped.startswith('- '):
            flush_paragraph()
            flow.append(Paragraph(inline(stripped[2:].strip()), bullet_style, bulletText='•'))
        elif stripped == '':
            flush_paragraph()
        else:
            paragraph_buffer.append(stripped)
        index += 1
    flush_paragraph()
    if code_buffer:
        flow.append(Preformatted('\n'.join(code_buffer), code_style))
    doc.build(flow, onFirstPage=footer, onLaterPages=footer)
    print(OUTPUT)


if __name__ == '__main__':
    build()
