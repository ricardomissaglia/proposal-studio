import json
import streamlit as st
from services.theme import PALETTE, inject_custom_css
from services.database import init_db, save_proposal, load_user_proposals
from services.auth_service import authenticate_user, register_user
from services.pdf_generator import build_proposal_pdf
from services.demo_data import DEMO_DATA
from services.database import init_db, save_proposal, load_user_proposals, get_connection

def delete_proposal(proposal_id: int, user_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM proposals WHERE id = ? AND user_id = ?", (proposal_id, user_id))
    conn.commit()


st.set_page_config(page_title="Proposal Studio | Missaglia's", page_icon="📑", layout="wide")
inject_custom_css()
init_db()

if "auth_user" not in st.session_state:
    st.session_state.auth_user = None
if "draft_base" not in st.session_state:
    st.session_state.draft_base = {}
if "editor_rev" not in st.session_state:
    st.session_state.editor_rev = 0

def render_login():
    st.markdown("""
        <div class="main-header">
            <h1 style="margin:0; font-size:2rem;">📑 Proposal Studio — Missaglia's ®</h1>
            <p style="margin:0.3rem 0 0 0; opacity:0.92;">Orquestrador Executivo de Propostas Técnicas & Comerciais</p>
        </div>
    """, unsafe_allow_html=True)

    col_login, col_demo = st.columns([1.2, 1], gap="large")

    with col_login:
        tab_entrar, tab_cadastrar = st.tabs(["🔐 Acesso Privado (Consultor)", "📝 Primeiro Cadastro"])
        with tab_entrar:
            with st.form("form_login"):
                u = st.text_input("Usuário")
                p = st.text_input("Senha", type="password")
                if st.form_submit_button("Entrar no Painel Privado", use_container_width=True):
                    user = authenticate_user(u, p)
                    if user:
                        st.session_state.auth_user = user
                        st.session_state.draft_base = {}
                        st.session_state.editor_rev += 1
                        st.rerun()
                    else:
                        st.error("Usuário ou senha inválidos.")

        with tab_cadastrar:
            with st.form("form_register"):
                fn = st.text_input("Nome Completo")
                nu = st.text_input("Usuário")
                np = st.text_input("Senha (mín. 8 caracteres)", type="password")
                ic = st.text_input("Código Mestre de Autorização", type="password")
                if st.form_submit_button("Criar Conta Protegida", use_container_width=True):
                    ok, msg = register_user(nu, fn, np, ic)
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)
    with col_demo:
        st.markdown(f"""
            <div style="background:white; padding:1.5rem; border-radius:12px; border-left:6px solid {PALETTE['pacifico_verde']}; box-shadow:0 2px 8px rgba(0,0,0,0.06);">
                <h3 style="color:{PALETTE['confianca_azul']}; margin-top:0;">👀 Modo Demonstração (Portfólio)</h3>
                <p style="color:#334155; font-size:0.95rem;">
                    Recrutador ou cliente? Teste o orquestrador agora com um projeto completo já carregado
                    (Diagnóstico + Escopo Detalhado + Sizing APF + Cronograma) e gere um PDF de exemplo.
                </p>
            </div>
        """, unsafe_allow_html=True)
        st.write("")
        if st.button("🚀 Entrar como Visitante (Demo)", use_container_width=True):
            st.session_state.auth_user = {"id": 0, "username": "demo", "full_name": "Visitante (Modo Demo)", "role": "guest"}
            st.session_state.draft_base = DEMO_DATA.copy()
            st.session_state.editor_rev += 1
            st.rerun()

if st.session_state.auth_user is None:
    render_login()
    st.stop()

user = st.session_state.auth_user
is_guest = user["role"] == "guest"

with st.sidebar:
    st.markdown(f"### 👤 {user['full_name']}")
    if is_guest:
        st.warning("Modo Demonstração ativo. Nenhum dado real é exibido ou gravado.")
    else:
        st.success("Sessão Privada ativa (Turso / SQLite).")
        if st.button("🗑️ Limpar Formulário (Novo Draft)", use_container_width=True):
            st.session_state.draft_base = {}
            st.session_state.editor_rev += 1
            st.rerun()

    if st.button("🚪 Sair", use_container_width=True):
        st.session_state.auth_user = None
        st.session_state.draft_base = {}
        st.rerun()

st.markdown("""
    <div class="main-header">
        <h2 style="margin:0;">📑 Proposal Studio — Missaglia's ®</h2>
        <p style="margin:0.2rem 0 0 0; opacity:0.9;">Ingestão Modular ou Edição Livre + Mesa de Calibragem Comercial + PDF Executivo</p>
    </div>
""", unsafe_allow_html=True)

tab_nova, tab_historico = st.tabs(["✍️ Montar & Calibrar Proposta (Draft)", "🗂️ Histórico & Revisões"])

with tab_nova:
    base = DEMO_DATA if is_guest else st.session_state.draft_base
    rev = st.session_state.editor_rev

    st.subheader("1. Ingestão Rápida dos Módulos Técnicos (Opcional por Escopo)")
    m1, m2, m3 = st.columns(3)

    apf_importado = {}
    with m1:
        usar_apf = st.checkbox("🟠 Incluir Sizing / Pontos de Função", value=bool(base.get("apf")) or is_guest, key=f"chk_apf_{rev}")
        dados_apf = None
        if usar_apf:
            st.markdown('<div class="module-card-apf"><strong>Function Point Estimator</strong></div>', unsafe_allow_html=True)
            up_apf = st.file_uploader("Importar JSON (APF)", type=["json"], key=f"f_apf_{rev}")
            if up_apf:
                apf_importado = json.load(up_apf)
                dados_apf = apf_importado
                st.success(f"JSON APF carregado: {dados_apf.get('total_pf', 0)} PF")
            else:
                def_apf = base.get("apf") or {"total_pf": 40, "horas_estimadas": 80, "stack": "Python / Streamlit"}
                pf_val = st.number_input("Total Pontos de Função (PF)", min_value=1, value=int(def_apf.get("total_pf", 40)), key=f"pf_v_{rev}")
                hr_val = st.number_input("Horas Estimadas", min_value=1, value=int(def_apf.get("horas_estimadas", 80)), key=f"hr_v_{rev}")
                st_val = st.text_input("Stack Tecnológica", value=def_apf.get("stack", "Python / Streamlit"), key=f"st_v_{rev}")
                dados_apf = {
                    "total_pf": pf_val, "horas_estimadas": hr_val, "stack": st_val,
                    "distribuicao_tipos": def_apf.get("distribuicao_tipos", {}),
                    "fases": def_apf.get("fases", []),
                    "resumo_funcoes_macro": def_apf.get("resumo_funcoes_macro", "")
                }

    with m2:
        usar_cloud = st.checkbox("🟢 Incluir Custos Cloud & FinOps", value=bool(base.get("cloud")) or is_guest, key=f"chk_cl_{rev}")
        dados_cloud = None
        if usar_cloud:
            st.markdown('<div class="module-card-cloud"><strong>Cloud Sizing Estimator</strong></div>', unsafe_allow_html=True)
            up_cloud = st.file_uploader("Importar JSON (Cloud)", type=["json"], key=f"f_cloud_{rev}")
            if up_cloud:
                dados_cloud = json.load(up_cloud)
                st.success(f"JSON Cloud carregado: {dados_cloud.get('provider', 'Cloud')}")
            else:
                def_cl = base.get("cloud") or {"provider": "GCP / Azure", "region": "São Paulo", "topologia": "Container + DB", "custo_mensal": 250.0}
                prov = st.text_input("Provedor Cloud", value=def_cl.get("provider", "GCP / Azure"), key=f"cl_p_{rev}")
                topo = st.text_input("Topologia Resumida", value=def_cl.get("topologia", "Container + DB"), key=f"cl_t_{rev}")
                cmes = st.number_input("Custo Mensal Estimado (R$)", min_value=0.0, value=float(def_cl.get("custo_mensal", 250.0)), step=50.0, key=f"cl_c_{rev}")
                dados_cloud = {"provider": prov, "region": "São Paulo", "topologia": topo, "custo_mensal": cmes, "custo_12m": cmes * 12}

    with m3:
        usar_risk = st.checkbox("🔴 Incluir Matriz de Riscos", value=bool(base.get("risk")) or is_guest, key=f"chk_rk_{rev}")
        dados_risk = None
        if usar_risk:
            st.markdown('<div class="module-card-risk"><strong>RiskVision Cloud</strong></div>', unsafe_allow_html=True)
            up_risk = st.file_uploader("Importar JSON (Riscos)", type=["json"], key=f"f_risk_{rev}")
            if up_risk:
                raw_risk = json.load(up_risk)
            elif apf_importado.get("destaques_auditoria_ia"):
                raw_risk = {"riscos": apf_importado["destaques_auditoria_ia"]}
            else:
                raw_risk = base.get("risk") or {"riscos": [{"titulo": "Mudança de regra de negócio durante execução", "nivel": "Médio", "mitigacao": "Validação semanal com entregas incrementais."}]}

            riscos_editados = []
            for idx, r in enumerate(raw_risk.get("riscos", [])[:8]):
                incluir_r = st.checkbox(f"Exibir Risco #{idx+1} no PDF", value=True, key=f"chk_rk_{idx}_{rev}")
                t_rk = st.text_input(f"Título Risco #{idx+1}", value=r.get("titulo", ""), key=f"tit_rk_{idx}_{rev}")
                m_rk = st.text_input(f"Mitigação #{idx+1}", value=r.get("mitigacao", ""), key=f"mit_rk_{idx}_{rev}")
                if incluir_r and t_rk.strip():
                    riscos_editados.append({"titulo": t_rk, "nivel": r.get("nivel", "Médio"), "mitigacao": m_rk})
            dados_risk = {"riscos": riscos_editados} if riscos_editados else None
    st.divider()
    st.subheader("2. Identificação, Objetivo & Diagnóstico")
    c1, c2, c3, c4 = st.columns([2, 2, 1.3, 0.9])
    cliente = c1.text_input("Nome do Cliente / Prospect", value=apf_importado.get("cliente") or base.get("cliente", ""), key=f"cli_{rev}")
    projeto = c2.text_input("Título do Projeto", value=apf_importado.get("projeto") or base.get("projeto", ""), key=f"prj_{rev}")
    status_opcoes = ["Draft / Rascunho", "Proposta Comercial v1.0", "Revisão Negociada v2.0", "Aprovada"]
    idx_st = status_opcoes.index(base.get("status")) if base.get("status") in status_opcoes else 1
    status_prop = c3.selectbox("Status / Versão", status_opcoes, index=idx_st, key=f"st_{rev}")
    validade = c4.number_input("Validade (dias)", min_value=5, max_value=60, value=int(base.get("validade", 15)), key=f"val_{rev}")

    briefing = st.text_area("1. Objetivo e Justificativa (Sem limite de tamanho)", value=apf_importado.get("descricao_escopo") or base.get("briefing", ""), height=130, key=f"brf_{rev}")

    with st.expander("🔍 2. Diagnóstico: Cenário Atual vs. Cenário Futuro (Opcional — Tabela Dinâmica)", expanded=bool(base.get("diagnostico_tabela"))):
        diagnostico_texto = st.text_area("Texto Introdutório do Diagnóstico (Opcional)", value=base.get("diagnostico_texto", ""), height=80, key=f"dg_txt_{rev}")
        diag_default = base.get("diagnostico_tabela") or [{"processo": "", "como_e_hoje": "", "como_sera": ""}]
        diag_editado = st.data_editor(
            diag_default, num_rows="dynamic", use_container_width=True,
            column_config={
                "processo": st.column_config.TextColumn("Processo / Área", width="medium"),
                "como_e_hoje": st.column_config.TextColumn("Como é hoje (Cenário Atual)", width="large"),
                "como_sera": st.column_config.TextColumn("Como será (Nova Plataforma)", width="large"),
            },
            key=f"editor_diagnostico_{rev}"
        )

    with st.expander("📋 3. Escopo Funcional Detalhado & Regras de Negócio (Sem Limite de Tamanho)", expanded=True):
        st.caption("Dica: Use '### Título da Subseção' para criar subtítulos no PDF e '- ' no início da linha para tópicos.")
        escopo_detalhado = st.text_area("Escopo Funcional Completo (Subseções, Fluxos e Regras de Negócio)", value=base.get("escopo_detalhado", ""), height=240, key=f"esc_{rev}")
        st.markdown("**Tabela de Parâmetros Configuráveis / Regras (Opcional — Adicione quantas linhas quiser)**")
        param_default = base.get("parametros_tabela") or [{"parametro": "", "tipo": "", "regra": ""}]
        param_editado = st.data_editor(
            param_default, num_rows="dynamic", use_container_width=True,
            column_config={
                "parametro": st.column_config.TextColumn("Parâmetro Configurável", width="medium"),
                "tipo": st.column_config.TextColumn("Tipo de Campo", width="small"),
                "regra": st.column_config.TextColumn("Regras de Negócio e Exemplo Prático", width="large"),
            },
            key=f"editor_parametros_{rev}"
        )
        r_col1, r_col2, r_col3 = st.columns(3)
        req_funcionais = r_col1.text_area("Requisitos Funcionais Resumidos (RF)", value=base.get("req_funcionais", ""), height=130, key=f"rf_{rev}")
        req_nao_funcionais = r_col2.text_area("Requisitos Não Funcionais (RNF)", value=base.get("req_nao_funcionais", ""), height=130, key=f"rnf_{rev}")
        entregaveis = r_col3.text_area("Entregáveis Formais", value=base.get("entregaveis", ""), height=130, key=f"ent_{rev}")

    with st.expander("🗄️ 4. Migração de Dados, Premissas & Exclusões de Escopo", expanded=bool(base.get("migracao_dados") or base.get("premissas"))):
        col_mig, col_prem = st.columns(2)
        migracao_dados = col_mig.text_area("Migração de Dados (Base Legada)", value=base.get("migracao_dados", ""), height=130, key=f"mig_{rev}")
        premissas = col_prem.text_area("Premissas & Fora de Escopo (Proteção Contratual)", value=base.get("premissas", ""), height=130, key=f"prm_{rev}")

    with st.expander("🗓️ 5. Cronograma Macro de Implantação (Sprints / Etapas — Opcional)", expanded=bool(base.get("cronograma_tabela"))):
        cron_default = base.get("cronograma_tabela") or [{"etapa": "Sprint 1: Arquitetura & Segurança", "prazo": "Semana 1", "entregaveis": ""}]
        cron_editado = st.data_editor(
            cron_default, num_rows="dynamic", use_container_width=True,
            column_config={
                "etapa": st.column_config.TextColumn("Sprint / Etapa", width="medium"),
                "prazo": st.column_config.TextColumn("Prazo Estimado", width="small"),
                "entregaveis": st.column_config.TextColumn("Entregáveis Principais", width="large"),
            },
            key=f"editor_cronograma_{rev}"
        )
    st.divider()
    st.subheader("6. Mesa de Calibragem Comercial (Draft de Prazo & Negociação)")

    prazo_sugerido_json = int(apf_importado.get("prazo_semanas_sugerido", 0))
    valor_sugerido_json = float(apf_importado.get("custo_total", 0.0))

    cal1, cal2, cal3, cal4 = st.columns(4)
    prazo_base = cal1.number_input("Prazo Técnico Base (Semanas)", min_value=1, max_value=104, value=prazo_sugerido_json if prazo_sugerido_json > 0 else int(base.get("prazo_base", 3)), key=f"pb_{rev}")
    gordura_prazo = cal2.number_input("Gordura de Segurança (+ Semanas)", min_value=0, max_value=20, value=int(base.get("gordura_prazo", 1)), key=f"gp_{rev}")
    prazo_final = prazo_base + gordura_prazo

    valor_base = cal3.number_input("Valor Técnico Base (R$)", min_value=0.0, value=valor_sugerido_json if valor_sugerido_json > 0 else float(base.get("valor_base", base.get("valor_dev", 9500.0))), step=500.0, key=f"vb_{rev}")
    ajuste_pct = cal4.number_input("Ajuste Comercial (% Desconto / + Margem)", min_value=-50.0, max_value=100.0, value=float(base.get("ajuste_pct", 0.0)), step=5.0, key=f"aj_{rev}")
    valor_final = round(valor_base * (1 + (ajuste_pct / 100.0)), 2)

    m_res1, m_res2, m_res3 = st.columns(3)
    m_res1.metric("Prazo Final na Proposta", f"{prazo_final} semanas", delta=f"+{gordura_prazo} sem. gordura" if gordura_prazo > 0 else "Sem gordura")
    m_res2.metric("Investimento Final Negociado", f"R$ {valor_final:,.2f}", delta=f"{ajuste_pct:+.1f}% sobre base" if ajuste_pct != 0 else "Valor integral")
    condicao_pag = m_res3.text_input("Condição de Pagamento", value=base.get("condicao_pagamento", "40% na aprovação | 30% na homologação | 30% na entrega final"), key=f"cp_{rev}")

    payload_atual = {
        "cliente": cliente, "projeto": projeto, "status": status_prop, "validade": validade,
        "prazo_base": prazo_base, "gordura_prazo": gordura_prazo, "prazo_semanas": prazo_final,
        "briefing": briefing, "diagnostico_texto": diagnostico_texto, "diagnostico_tabela": diag_editado,
        "escopo_detalhado": escopo_detalhado, "parametros_tabela": param_editado,
        "req_funcionais": req_funcionais, "req_nao_funcionais": req_nao_funcionais, "entregaveis": entregaveis,
        "migracao_dados": migracao_dados, "premissas": premissas, "cronograma_tabela": cron_editado,
        "valor_base": valor_base, "ajuste_pct": ajuste_pct, "valor_dev": valor_final,
        "condicao_pagamento": condicao_pag, "apf": dados_apf, "cloud": dados_cloud, "risk": dados_risk
    }

    col_act1, col_act2 = st.columns(2)
    with col_act1:
        if not is_guest:
            if st.button("💾 Salvar Draft / Proposta no Banco Privado", use_container_width=True):
                if not cliente.strip() or not projeto.strip():
                    st.error("Preencha o Nome do Cliente e o Título do Projeto antes de salvar.")
                else:
                    save_proposal(user["id"], payload_atual)
                    st.success("Proposta salva com sucesso no seu histórico privado!")
        else:
            st.info("🔒 Faça login como consultor para salvar drafts no banco de dados.")

    with col_act2:
        pdf_bytes = build_proposal_pdf(payload_atual)
        nome_arquivo = f"Proposta_{cliente.strip().replace(' ', '_') or 'Executiva'}.pdf"
        st.download_button(label="📥 Gerar & Baixar Proposta Executiva em PDF", data=pdf_bytes, file_name=nome_arquivo, mime="application/pdf", type="primary", use_container_width=True)

with tab_historico:
    if is_guest:
        st.warning("🔒 O histórico de prospects é exclusivo da área autenticada do consultor.")
    else:
        rows = load_user_proposals(user["id"])
        if not rows:
            st.info("Nenhuma proposta salva ainda. Crie seu primeiro draft na aba ao lado!")
        else:
            for row in rows:
                pid, p_cli, p_proj, p_val, p_json, p_date = row
                parsed = json.loads(p_json)
                st_tag = parsed.get("status", "Salva")
                with st.expander(f"#{pid} | [{st_tag}] {p_cli} — {p_proj} (R$ {p_val:,.2f}) • {p_date}"):
                    st.write(f"**Escopo:** {parsed.get('briefing', '')}")
                    b_edit, b_pdf, b_del = st.columns([1.2, 1.2, 1.0])
                    if b_edit.button(f"✏️ Carregar no Editor (#{pid})", key=f"edit_{pid}", use_container_width=True):
                        st.session_state.draft_base = parsed
                        st.session_state.editor_rev += 1
                        st.rerun()
                    pdf_hist = build_proposal_pdf(parsed)
                    nome_hist = f"Proposta_{pid}_{p_cli.strip().replace(' ', '_')}.pdf"
                    b_pdf.download_button(label=f"📥 Reemitir PDF (#{pid})", data=pdf_hist, file_name=nome_hist, mime="application/pdf", key=f"dl_hist_{pid}", use_container_width=True)
                    with b_del:
                        confirm_del = st.checkbox("Confirmar", key=f"chk_del_{pid}")
                        if st.button("🗑️ Excluir", key=f"del_{pid}", disabled=not confirm_del, use_container_width=True):
                            delete_proposal(pid, user["id"])
                            st.rerun()
