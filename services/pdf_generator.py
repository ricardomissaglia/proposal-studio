import io
import os
import html
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image as RLImage
from services.theme import PALETTE
from services.pdf_components import (
    NumberedCanvas, get_pdf_styles, safe_html,
    append_clean_paragraphs, append_zebra_cards, make_styled_table, build_apf_bar_chart
)

def build_proposal_pdf(data: dict) -> bytes:
    buffer = io.BytesIO()
    projeto_str = str(data.get("projeto", "Projeto de Tecnologia"))
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=40, leftMargin=40, topMargin=46, bottomMargin=48, title=f"Proposta Comercial - {data.get('cliente', 'Cliente')}")
    st = get_pdf_styles()
    c_azul_esc = colors.HexColor("#0F294A")
    hoje = datetime.now().strftime("%d/%m/%Y")
    cliente_html = safe_html(data.get("cliente", "-"))
    projeto_html = html.escape(projeto_str)
    status_html = html.escape(str(data.get("status", "Proposta Comercial")))

    story = []
    # ==================== PÁGINA 1: CAPA EXECUTIVA ====================
    rainbow = Table([["", "", "", "", ""]], colWidths=[103, 103, 103, 103, 103], rowHeights=[6])
    rainbow.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), colors.HexColor(PALETTE["confianca_azul"])),
        ("BACKGROUND", (1, 0), (1, 0), colors.HexColor(PALETTE["criativo_roxo"])),
        ("BACKGROUND", (2, 0), (2, 0), colors.HexColor(PALETTE["amigavel_laranja"])),
        ("BACKGROUND", (3, 0), (3, 0), colors.HexColor(PALETTE["otimismo_amarelo"])),
        ("BACKGROUND", (4, 0), (4, 0), colors.HexColor(PALETTE["pacifico_verde"])),
    ]))
    story.extend([rainbow, Spacer(1, 14)])

    capa_path = os.path.join("assets", "capa_missaglia.png")
    if os.path.exists(capa_path):
        story.extend([RLImage(capa_path, width=515, height=289), Spacer(1, 16)])

    cover_hero = Table([[Paragraph(
        f"<font size='9.5' color='{PALETTE['otimismo_amarelo']}'><b>PROPOSTA TÉCNICA E COMERCIAL  •  {status_html.upper()}</b></font><br/><br/>"
        f"<font size='16' color='white'><b>{projeto_html}</b></font>", st["hero"]
    )]], colWidths=[515])
    cover_hero.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), c_azul_esc), ("LINEBEFORE", (0, 0), (0, -1), 6, colors.HexColor(PALETTE["amigavel_laranja"])),
        ("TOPPADDING", (0, 0), (-1, -1), 16), ("BOTTOMPADDING", (0, 0), (-1, -1), 16), ("LEFTPADDING", (0, 0), (-1, -1), 18), ("RIGHTPADDING", (0, 0), (-1, -1), 18),
    ]))
    story.extend([cover_hero, Spacer(1, 16)])

    t_meta = make_styled_table([
        ["Campo", "Detalhamento da Proposta"],
        ["PREPARADO PARA (CLIENTE):", Paragraph(f"<b>{cliente_html}</b>", st["cell"])],
        ["DATA DE EMISSÃO:", Paragraph(hoje, st["cell"])],
        ["VALIDADE DA PROPOSTA:", Paragraph(f"{data.get('validade', 15)} dias corridos", st["cell"])],
        ["PRAZO ESTIMADO DE ENTREGA:", Paragraph(f"{data.get('prazo_semanas', 4)} semanas", st["cell"])],
        ["CONSULTOR RESPONSÁVEL:", Paragraph("Ricardo Sergio Missaglia  •  rickmissaglia@gmail.com  •  +55 (11) 97583-1934", st["cell"])],
        ["PORTFÓLIO & REFERÊNCIAS:", Paragraph("https://www.itrustyou.com.br", st["cell"])],
    ], [185, 330], "#0F294A", "#F8FAFC")

    story.extend([t_meta, Spacer(1, 14), Paragraph("<font size='8' color='#64748B'>Documento confidencial elaborado sob medida.</font>", st["center_note"]), PageBreak()])

    # ==================== PÁGINAS INTERNAS ====================
    sec = 1
    story.append(Paragraph(f"<font color='{PALETTE['criativo_roxo']}'>■</font> {sec}. Objetivo e Justificativa", st["h2"]))
    sec += 1
    append_clean_paragraphs(story, data.get("briefing", "").strip() or "Escopo detalhado conforme levantamento técnico.", st)

    diag_rows = [r for r in data.get("diagnostico_tabela", []) if any(str(v).strip() for v in r.values())]
    diag_txt = data.get("diagnostico_texto", "").strip()
    if diag_rows or diag_txt:
        story.append(Paragraph(f"<font color='{PALETTE['confianca_azul']}'>■</font> {sec}. Diagnóstico: Cenário Atual vs. Cenário Futuro", st["h2"]))
        sec += 1
        append_clean_paragraphs(story, diag_txt, st)
        if diag_rows:
            rows = [["Processo / Área", "Como é hoje (Cenário Atual)", "Como será (Nova Solução)"]] + [
                [Paragraph(safe_html(r.get("processo", "-")), st["cell_bold"]), Paragraph(safe_html(r.get("como_e_hoje", "-")), st["cell"]), Paragraph(safe_html(r.get("como_sera", "-")), st["cell"])]
                for r in diag_rows
            ]
            story.extend([make_styled_table(rows, [125, 195, 195], PALETTE["confianca_azul"], "#F8FAFC"), Spacer(1, 8)])
    escopo_det = data.get("escopo_detalhado", "").strip()
    param_rows = [r for r in data.get("parametros_tabela", []) if any(str(v).strip() for v in r.values())]
    req_f, req_nf, entreg = data.get("req_funcionais", "").strip(), data.get("req_nao_funcionais", "").strip(), data.get("entregaveis", "").strip()
    if escopo_det or param_rows or req_f or req_nf or entreg:
        story.append(Paragraph(f"<font color='{PALETTE['amigavel_laranja']}'>■</font> {sec}. Escopo Funcional e Especificações Técnicas", st["h2"]))
        sec += 1
        append_zebra_cards(story, escopo_det, st)
        if param_rows:
            story.append(Spacer(1, 6))
            rows = [["Parâmetro Configurável", "Tipo de Campo", "Regras de Negócio e Exemplo Prático"]] + [
                [Paragraph(safe_html(r.get("parametro", "-")), st["cell_bold"]), Paragraph(safe_html(r.get("tipo", "-")), st["cell"]), Paragraph(safe_html(r.get("regra", "-")), st["cell"])]
                for r in param_rows
            ]
            story.extend([make_styled_table(rows, [145, 110, 260], PALETTE["amigavel_laranja"], "#FFF7ED"), Spacer(1, 8)])
        for title_sub, txt_sub in [("Requisitos Funcionais Resumidos (RF)", req_f), ("Requisitos Não Funcionais (RNF)", req_nf), ("Entregáveis Formais", entreg)]:
            if txt_sub:
                story.append(Paragraph(title_sub, st["h3"]))
                append_zebra_cards(story, txt_sub, st)

    migracao, premissas = data.get("migracao_dados", "").strip(), data.get("premissas", "").strip()
    if migracao or premissas:
        story.append(Paragraph(f"<font color='{PALETTE['pacifico_verde']}'>■</font> {sec}. Migração de Dados, Premissas e Exclusões de Escopo", st["h2"]))
        sec += 1
        if migracao:
            story.append(Paragraph("Migração de Dados (Base Legada)", st["h3"]))
            append_clean_paragraphs(story, migracao, st)
        if premissas:
            story.append(Paragraph("Premissas & Fora de Escopo (Proteção Contratual)", st["h3"]))
            append_clean_paragraphs(story, premissas, st)

    apf = data.get("apf")
    if apf:
        story.append(Paragraph(f"<font color='{PALETTE['amigavel_laranja']}'>■</font> {sec}. Dimensionamento Funcional e Esforço (APF)", st["h2"]))
        sec += 1
        apf_rows = [
            ["Métrica / Indicador", "Valor Estimado"],
            ["Tamanho Funcional Total", f"{apf.get('total_pf', 0)} Pontos de Função (PF)"],
            ["Esforço Técnico Estimado", f"{apf.get('horas_estimadas', 0)} horas"],
            ["Stack / Produtividade Aplicada", Paragraph(safe_html(apf.get("stack", "Python / Arquitetura Modular")), st["cell"])]
        ]
        if apf.get("resumo_funcoes_macro"):
            apf_rows.append(["Composição Funcional", Paragraph(safe_html(apf["resumo_funcoes_macro"]), st["cell"])])
        story.extend([make_styled_table(apf_rows, [200, 315], PALETTE["amigavel_laranja"], "#FFF7ED"), Spacer(1, 8)])
        chart = build_apf_bar_chart(apf.get("distribuicao_tipos", {}))
        if chart:
            story.extend([chart, Spacer(1, 8)])
        if apf.get("fases"):
            f_rows = [["Fase do Ciclo de Vida", "Peso (%)", "Esforço (h)", "Prazo (Dias Úteis)"]] + [
                [Paragraph(safe_html(f.get("fase", "-")), st["cell"]), f"{f.get('percentual', 0):.0f}%", f"{f.get('horas', 0):.1f} h", f"{f.get('dias_uteis', 0):.1f} dias"]
                for f in apf["fases"]
            ]
            story.extend([make_styled_table(f_rows, [245, 75, 95, 100], "#334155", "#F8FAFC"), Spacer(1, 8)])

    cloud = data.get("cloud")
    if cloud:
        story.append(Paragraph(f"<font color='{PALETTE['pacifico_verde']}'>■</font> {sec}. Arquitetura Cloud & Estimativa FinOps", st["h2"]))
        sec += 1
        c_rows = [
            ["Parâmetro de Infraestrutura", "Especificação / Estimativa"],
            ["Provedor / Região", Paragraph(safe_html(f"{cloud.get('provider', 'Cloud')} ({cloud.get('region', 'São Paulo')})"), st["cell"])],
            ["Topologia Resumida", Paragraph(safe_html(cloud.get("topologia", "Ambiente Gerenciado em Nuvem")), st["cell"])],
            ["Custo Mensal Estimado (Run-rate)", f"R$ {cloud.get('custo_mensal', 0):,.2f} / mês"],
            ["Projeção TCO (12 Meses)", f"R$ {cloud.get('custo_12m', cloud.get('custo_mensal', 0)*12):,.2f}"]
        ]
        story.extend([make_styled_table(c_rows, [260, 255], PALETTE["pacifico_verde"], "#F7FEE7"), Spacer(1, 8)])

    risk = data.get("risk")
    if risk and risk.get("riscos"):
        story.append(Paragraph(f"<font color='{PALETTE['excitacao_vermelho']}'>■</font> {sec}. Governança e Matriz de Riscos Mapeados", st["h2"]))
        sec += 1
        r_rows = [["Risco Identificado", "Criticidade", "Plano de Mitigação"]] + [
            [Paragraph(safe_html(r.get("titulo", "-")), st["cell"]), r.get("nivel", "Médio"), Paragraph(safe_html(r.get("mitigacao", "-")), st["cell"])]
            for r in risk["riscos"]
        ]
        story.extend([make_styled_table(r_rows, [180, 75, 260], PALETTE["excitacao_vermelho"], "#FFF1F2"), Spacer(1, 8)])

    cron_rows = [r for r in data.get("cronograma_tabela", []) if any(str(v).strip() for v in r.values())]
    if cron_rows:
        story.append(Paragraph(f"<font color='{PALETTE['criativo_roxo']}'>■</font> {sec}. Cronograma Macro de Implantação", st["h2"]))
        sec += 1
        cr_data = [["Sprint / Etapa", "Prazo Estimado", "Entregáveis Principais"]] + [
            [Paragraph(safe_html(r.get("etapa", "-")), st["cell_bold"]), Paragraph(safe_html(r.get("prazo", "-")), st["cell"]), Paragraph(safe_html(r.get("entregaveis", "-")), st["cell"])]
            for r in cron_rows
        ]
        story.extend([make_styled_table(cr_data, [150, 95, 270], PALETTE["criativo_roxo"], "#FAF5FF"), Spacer(1, 8)])

    story.append(Paragraph(f"<font color='{PALETTE['otimismo_amarelo']}'>■</font> {sec}. Investimento e Condições Comerciais", st["h2"]))
    val_dev, val_base = float(data.get("valor_dev", 0)), float(data.get("valor_base", data.get("valor_dev", 0)))
    ajuste_pct, val_cloud = float(data.get("ajuste_pct", 0.0)), (float(cloud.get("custo_mensal", 0)) if cloud else 0.0)
    fin_rows = [["Item Comercial", "Valor / Condição"]]
    if ajuste_pct < 0 and val_base > val_dev:
        fin_rows.append([Paragraph("Valor Base de Referência Técnica", st["cell"]), Paragraph(f"R$ {val_base:,.2f} (Desconto comercial aplicado: {abs(ajuste_pct):.1f}%)", st["cell"])])
    fin_rows.extend([
        [Paragraph("Investimento Final — Desenvolvimento, Implantação e Entrega", st["cell_bold"]), Paragraph(f"R$ {val_dev:,.2f}", st["cell_bold"])],
        [Paragraph("Estimativa de Infraestrutura Cloud (Pago direto ao provedor)", st["cell"]), Paragraph(f"R$ {val_cloud:,.2f} / mês" if cloud else "Não aplicável / Infraestrutura do cliente", st["cell"])],
        [Paragraph("Condição de Pagamento", st["cell"]), Paragraph(safe_html(data.get("condicao_pagamento", "40% na aprovação | 30% na homologação | 30% na entrega final")), st["cell"])],
        [Paragraph("Garantia Técnica", st["cell"]), Paragraph("30 dias após o Go-Live para ajustes de escopo entregue", st["cell"])]
    ])
    t_fin = make_styled_table(fin_rows, [255, 260], PALETTE["otimismo_amarelo"], "#FEFCE8")
    t_fin.setStyle(TableStyle([("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor(PALETTE["texto_escuro"]))]))
    story.extend([t_fin, Spacer(1, 18)])

    aceite = Table([[Paragraph(
        f"<b>TERMO DE ACEITE E AUTORIZAÇÃO DE INÍCIO</b><br/><br/>De acordo com o escopo técnico, prazos e condições comerciais apresentados nesta proposta para <b>{cliente_html}</b>.<br/><br/>"
        f"Local e Data: ____________________________________, ______ / ______ / 2026<br/><br/>_____________________________________________________<br/><b>{cliente_html}</b> (Aprovação do Cliente / Contratante)", st["cell"]
    )]], colWidths=[515])
    aceite.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")), ("LINEBEFORE", (0, 0), (0, -1), 4, colors.HexColor(PALETTE["confianca_azul"])), ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")), ("PADDING", (0, 0), (-1, -1), 12)]))
    story.append(aceite)

    doc.build(story, canvasmaker=lambda *args, **kwargs: NumberedCanvas(*args, project_title=projeto_str, **kwargs))
    return buffer.getvalue()
