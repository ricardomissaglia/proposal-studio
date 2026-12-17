import os
import html
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle, Image as RLImage
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.pdfgen import canvas
from services.theme import PALETTE

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        self.project_title = kwargs.pop("project_title", "Proposta Técnica e Comercial")
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_header_footer(num_pages)
            super().showPage()
        super().save()

    def draw_header_footer(self, page_count: int):
        page_num = self._pageNumber
        w, h = A4
        if page_num == 1:
            return
        self.saveState()
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(40, h - 34, w - 40, h - 34)
        self.setFont("Helvetica-Bold", 8.0)
        self.setFillColor(colors.HexColor(PALETTE["confianca_azul"]))
        self.drawString(40, h - 27, "MISSAGLIA'S ®")
        self.setFont("Helvetica", 7.8)
        self.setFillColor(colors.HexColor("#64748B"))
        titulo_cab = self.project_title if len(self.project_title) <= 92 else self.project_title[:89] + "..."
        self.drawRightString(w - 40, h - 27, titulo_cab)

        self.line(40, 36, w - 40, 36)
        self.setFont("Helvetica", 7.8)
        self.setFillColor(colors.HexColor("#475569"))
        self.drawString(40, 24, "Ricardo Sergio Missaglia  •  https://www.itrustyou.com.br  •  rickmissaglia@gmail.com  •  (11) 97583-1934")
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor(PALETTE["confianca_azul"]))
        self.drawRightString(w - 40, 24, f"Página {page_num} de {page_count}")
        self.restoreState()


def get_pdf_styles():
    base = getSampleStyleSheet()
    c_texto = colors.HexColor(PALETTE["texto_escuro"])
    c_azul = colors.HexColor(PALETTE["confianca_azul"])
    c_azul_esc = colors.HexColor("#0F294A")
    return {
        "body": ParagraphStyle("BodyElegant", parent=base["Normal"], fontSize=9.6, leading=14.5, textColor=c_texto, alignment=TA_JUSTIFY, spaceAfter=6),
        "bullet": ParagraphStyle("BulletElegant", parent=base["Normal"], fontSize=9.4, leading=14, textColor=c_texto, leftIndent=14, spaceAfter=4),
        "card": ParagraphStyle("CardScope", parent=base["Normal"], fontSize=9.0, leading=13.5, textColor=c_texto),
        "sub": ParagraphStyle("SubScope", parent=base["Normal"], fontSize=10.2, leading=14, textColor=c_azul_esc),
        "cell": ParagraphStyle("CellCustom", parent=base["Normal"], fontSize=8.8, leading=12.8, textColor=c_texto),
        "cell_bold": ParagraphStyle("CellBoldCustom", parent=base["Normal"], fontSize=8.8, leading=12.8, textColor=c_texto, fontName="Helvetica-Bold"),
        "h2": ParagraphStyle("H2Custom", parent=base["Heading2"], fontSize=12.5, leading=16, textColor=c_azul_esc, spaceBefore=12, spaceAfter=7, keepWithNext=True),
        "h3": ParagraphStyle("H3Custom", parent=base["Heading3"], fontSize=10.3, leading=14, textColor=c_azul, spaceBefore=8, spaceAfter=4, keepWithNext=True),
        "center_note": ParagraphStyle("CoverNote", parent=base["Normal"], alignment=TA_CENTER, leading=11),
        "hero": ParagraphStyle("CoverTitleText", parent=base["Normal"], leading=18),
    }

def safe_html(text: str) -> str:
    return html.escape(str(text)).replace("\n", "<br/>") if text else ""

def _clean_bullet(line: str) -> str:
    return line.lstrip("-•*■▪ ").strip()

def append_clean_paragraphs(story: list, text: str, st: dict):
    if not text or not text.strip():
        return
    for raw_line in text.strip().splitlines():
        line = raw_line.strip()
        if not line:
            story.append(Spacer(1, 5))
            continue
        if line[0] in ("-", "•", "*", "■", "▪"):
            story.append(Paragraph(f"•  {html.escape(_clean_bullet(line))}", st["bullet"]))
        else:
            story.append(Paragraph(html.escape(line), st["body"]))


def append_zebra_cards(story: list, text: str, st: dict):
    if not text or not text.strip():
        return
    bg_even, bg_odd = colors.HexColor("#F8FAFC"), colors.HexColor("#EEF3F8")
    accents = [colors.HexColor(PALETTE[k]) for k in ("amigavel_laranja", "criativo_roxo", "confianca_azul", "pacifico_verde")]
    card_idx, sub_idx, buf = 0, 0, []

    def flush(lines, c_i, s_i):
        if not lines:
            return
        tbl = Table([[Paragraph("<br/>".join(html.escape(l) for l in lines), st["card"])]], colWidths=[515], splitByRow=1)
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), bg_even if c_i % 2 == 0 else bg_odd),
            ("LINEBEFORE", (0, 0), (0, -1), 3.5, accents[s_i % len(accents)]),
            ("BOX", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
            ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ]))
        story.extend([tbl, Spacer(1, 3.5)])

    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            flush(buf, card_idx, sub_idx)
            if buf:
                card_idx += 1
                buf = []
            continue
        is_h = line.startswith(("#", "3.", "4.", "5.", "6.", "7.", "8.", "9.")) and len(line) < 95
        is_code = any(line.startswith(p) for p in ("SEC-", "CAD-", "PRE-", "MAT-", "CON-", "FIN-", "COM-", "RF0", "RF1", "NF-", "AT-", "DP-"))
        is_b = line.startswith(("- ", "• ", "* "))
        if is_h:
            flush(buf, card_idx, sub_idx)
            buf, card_idx, sub_idx = [], 0, sub_idx + 1
            h_tbl = Table([[Paragraph(f"<b>{html.escape(line.lstrip('#').strip())}</b>", st["sub"])]], colWidths=[515])
            h_tbl.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F1F5F9")),
                ("LINEBEFORE", (0, 0), (0, -1), 5, accents[sub_idx % len(accents)]),
                ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5), ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ]))
            story.extend([Spacer(1, 6), h_tbl, Spacer(1, 4)])
        elif is_code or is_b:
            flush(buf, card_idx, sub_idx)
            if buf:
                card_idx += 1
            buf = [_clean_bullet(line) if is_b else line]
        else:
            buf.append(line)
    flush(buf, card_idx, sub_idx)

def make_styled_table(rows: list, widths: list, header_hex: str, zebra_hex: str = "#F8FAFC") -> Table:
    tbl = Table(rows, colWidths=widths, repeatRows=1, splitByRow=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(header_hex)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 9.0),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 6),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor(zebra_hex)]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
    ]))
    return tbl

def build_apf_bar_chart(distribuicao: dict) -> Drawing | None:
    if not distribuicao:
        return None
    itens = [(k, float(v.get("pf_local", 0)) if isinstance(v, dict) else float(v or 0)) for k, v in distribuicao.items()]
    itens = [(k, v) for k, v in itens if v > 0]
    if not itens:
        return None
    nomes = {"ALI": "ALI (Bases Internas)", "AIE": "AIE (Integrações Ext.)", "EE": "EE (Entradas / Telas)", "SE": "SE (Saídas / Relatórios)", "CE": "CE (Consultas)"}
    max_val = max(v for _, v in itens) or 1.0
    height = len(itens) * 20 + 28
    d = Drawing(515, height)
    d.add(Rect(0, 0, 515, height, fillColor=colors.HexColor("#FFF7ED"), strokeColor=colors.HexColor("#FED7AA"), strokeWidth=0.6))
    d.add(String(10, height - 15, "Distribuição Funcional por Tipo de Componente (PF)", fontName="Helvetica-Bold", fontSize=8.5, fillColor=colors.HexColor("#9A3412")))
    for idx, (cod, val) in enumerate(itens):
        y = height - 34 - (idx * 20)
        d.add(String(10, y + 3, nomes.get(cod, cod), fontName="Helvetica", fontSize=8.2, fillColor=colors.HexColor(PALETTE["texto_escuro"])))
        bar_w = max(4, (val / max_val) * 300)
        d.add(Rect(145, y, bar_w, 12, fillColor=colors.HexColor(PALETTE["amigavel_laranja"]), strokeWidth=0))
        d.add(String(145 + bar_w + 6, y + 3, f"{val:.1f} PF", fontName="Helvetica-Bold", fontSize=8.2, fillColor=colors.HexColor(PALETTE["texto_escuro"])))
    return d
