DEMO_DATA = {
    "cliente": "Empresa Exemplo S.A. (Demonstração)",
    "projeto": "Plataforma de Gestão de Matrículas, Canais Comerciais e Comissões",
    "status": "Proposta Comercial v1.0",
    "validade": 15,
    "prazo_base": 5,
    "gordura_prazo": 1,
    "briefing": (
        "Substituir o fluxo operacional atual por uma aplicação web centralizada desenvolvida em Python "
        "(Streamlit) com banco de dados em nuvem Turso (SQLite)."
    ),
    "diagnostico_texto": "",
    "diagnostico_tabela": [
        {
            "processo": "Captação de Dados",
            "como_e_hoje": "Equipe coleta dados manualmente e preenche formulários (sujeito a erros).",
            "como_sera": "Vendas lança apenas o curso; o próprio cliente preenche seus dados via portal seguro."
        },
        {
            "processo": "Canais e Comissões",
            "como_e_hoje": "Inexistente na estrutura atual; sem suporte a recorrência ou conciliação.",
            "como_sera": "Cadastro parametrizado de canais, parceiros e regras híbridas de comissão."
        }
    ],
    "escopo_detalhado": (
        "### 3.1. Fluxo de Matrícula (Ponta a Ponta)\n"
        "- Pré-Matrícula: Seleção de 1 até 3 cursos simultâneos com trava de conflito de horários.\n"
        "- Portal de Autoatendimento: Disparo de e-mail com link e senha randômica válida por 3 horas.\n"
        "- Geração Oficial do RA: Código sequencial único na máscara AAAA-00001-CURSO-DIAHORA.\n\n"
        "### 3.2. Canais Comerciais e Modalidades de Comissão\n"
        "- Cadastro de Canais de Venda, Empresas Parceiras e Vendedores.\n"
        "- Regras híbridas combinando comissão pontual na matrícula e recorrência sobre parcelas pagas."
    ),
    "parametros_tabela": [
        {"parametro": "% sobre Taxa de Matrícula", "tipo": "Numérico decimal", "regra": "Percentual aplicado sobre a entrada (ex.: 50%)."},
        {"parametro": "% Recorrente (Mensalidades)", "tipo": "Numérico + Prazo", "regra": "Percentual sobre parcelas pagas (ex.: 10% durante o contrato)."},
        {"parametro": "Janela de Estorno", "tipo": "Numérico (Dias)", "regra": "Estorno automático de 100% se cancelar em até 7 dias corridos."}
    ],
    "req_funcionais": "- RF01: Cadastro mestre unificado de alunos e responsáveis.\n- RF02: Controle de acesso RBAC e logs.",
    "req_nao_funcionais": "- RNF01: Senhas criptografadas e tokens de 3h.\n- RNF02: Exportação em Excel, CSV e PDF.",
    "entregaveis": "- Código-fonte documentado + Aplicação em nuvem + Carga da base legada + Manual.",
    "migracao_dados": "- Carga Inicial Estruturada: Importação e saneamento dos dados históricos.\n- Preservação de Histórico: Manutenção integral dos RAs antigos.",
    "premissas": "- Fornecimento de credenciais e planilhas legadas antes do início.\n- Fora de Escopo Fase 1: Integração via API/Webhooks externos.",
    "cronograma_tabela": [
        {"etapa": "Sprint 1: Arquitetura & Segurança", "prazo": "Semana 1", "entregaveis": "Banco Turso, tabelas, login, RBAC e logs."},
        {"etapa": "Sprint 2: Cadastros & Migração", "prazo": "Semana 2", "entregaveis": "Cadastros gerais, regras de comissão e carga histórica."},
        {"etapa": "Sprint 3: Fluxo de Matrícula", "prazo": "Semanas 3 e 4", "entregaveis": "Pré-matrícula, portal do cliente (token 3h) e RA."},
        {"etapa": "Sprint 4: Comissões & Relatórios", "prazo": "Semana 5", "entregaveis": "Baixa de parcelas, motor de comissões e dashboards."},
        {"etapa": "Sprint 5: Homologação & Go-Live", "prazo": "Semana 6", "entregaveis": "Testes assistidos, treinamento e virada de chave."}
    ],
    "valor_base": 24000.0,
    "ajuste_pct": 0.0,
    "condicao_pagamento": "40% na aprovação | 30% na homologação | 30% na entrega final",
    "apf": {"total_pf": 243, "horas_estimadas": 972, "stack": "Python + Streamlit + Turso (SQLite)"},
    "cloud": {"provider": "Streamlit Cloud + Turso", "region": "São Paulo", "topologia": "App + SQLite Edge", "custo_mensal": 150.0, "custo_12m": 1800.0},
    "risk": {
        "riscos": [
            {"titulo": "Inconsistências na planilha legada", "nivel": "Médio", "mitigacao": "Saneamento prévio com log de exceções."},
            {"titulo": "Alteração de regras de comissão", "nivel": "Alto", "mitigacao": "Motor parametrizável com versionamento."}
        ]
    }
}
