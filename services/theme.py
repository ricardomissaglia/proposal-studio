import streamlit as st

PALETTE = {
    "confianca_azul": "#0077D4",
    "otimismo_amarelo": "#F4B400",
    "amigavel_laranja": "#F57C20",
    "pacifico_verde": "#76B82A",
    "excitacao_vermelho": "#F41C3E",
    "criativo_roxo": "#B565D8",
    "equilibrio_cinza": "#8C969E",
    "bg_claro": "#EEF2F6",
    "texto_escuro": "#1E293B",
}

def inject_custom_css():
    st.markdown(
        f"""
        <style>
        /* Cursor laranja visível em todos os campos de texto e tabelas */
        input, textarea, [contenteditable="true"] {{
            caret-color: {PALETTE['amigavel_laranja']} !important;
        }}
        .main-header {{
            background: linear-gradient(90deg, {PALETTE['confianca_azul']} 0%, #0056A3 100%);
            padding: 1.8rem;
            border-radius: 12px;
            color: white;
            margin-bottom: 1.5rem;
            border-bottom: 5px solid {PALETTE['otimismo_amarelo']};
            box-shadow: 0 4px 12px rgba(0, 119, 212, 0.15);
        }}
        .module-card-apf {{
            border-left: 6px solid {PALETTE['amigavel_laranja']};
            background-color: white;
            padding: 0.8rem 1rem;
            border-radius: 8px;
            box-shadow: 0 2px 6px rgba(0,0,0,0.06);
            margin-bottom: 0.6rem;
            color: {PALETTE['texto_escuro']};
        }}
        .module-card-cloud {{
            border-left: 6px solid {PALETTE['pacifico_verde']};
            background-color: white;
            padding: 0.8rem 1rem;
            border-radius: 8px;
            box-shadow: 0 2px 6px rgba(0,0,0,0.06);
            margin-bottom: 0.6rem;
            color: {PALETTE['texto_escuro']};
        }}
        .module-card-risk {{
            border-left: 6px solid {PALETTE['excitacao_vermelho']};
            background-color: white;
            padding: 0.8rem 1rem;
            border-radius: 8px;
            box-shadow: 0 2px 6px rgba(0,0,0,0.06);
            margin-bottom: 0.6rem;
            color: {PALETTE['texto_escuro']};
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
