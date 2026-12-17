# 📄 Proposal Studio — Orquestrador Executivo de Propostas Técnicas & Comerciais

![Python](https://shields.io)
![Streamlit](https://shields.io)
![ReportLab](https://shields.io)
![Turso](https://shields.io)

O **Proposal Studio** é uma aplicação web desenvolvida em **Python e Streamlit** que atua como o **núcleo orquestrador de pré-vendas e consultoria** dentro do ecossistema **Missaglia's ®**. Ele consolida, de forma modular, os dados técnicos exportados (`.json`) por sistemas especialistas de Engenharia de Software, Cloud FinOps e Governança de Riscos para gerar propostas comerciais executivas em PDF em poucos minutos.

---

## 🎯 Problema Resolvido & Arquitetura ("Hub & Spokes")

Na rotina de consultoria e projetos sob medida, elaborar propostas técnicas precisas exige cruzar esforço de desenvolvimento, custos de infraestrutura em nuvem e matrizes de risco — sem expor dados confidenciais de clientes em ambientes públicos.

O **Proposal Studio** resolve esse gargalo operando em uma arquitetura **Hub & Spokes**:
* **Núcleo Orquestrador (Hub):** Centraliza identificação do prospect, escopo de negócio, Requisitos Funcionais (RF), Requisitos Não Funcionais (RNF), Entregáveis Formais e Premissas Contratuais.
* **Ingestão Modular (Spokes):** Consome arquivos `.json` padronizados provenientes de três aplicações independentes (aplicáveis sob demanda conforme o escopo do cliente):
  1. **Function Point & Software Sizing Estimator:** Importa contagem IFPUG/NESMA, horas estimadas, composição macro funcional, gráfico vetorial de distribuição por tipo e cronograma por fases.
  2. **Cloud Sizing & Cost Estimator:** Importa provedor de referência (GCP/Azure), topologia dimensionada, custo mensal em BRL e projeção TCO (12 e 36 meses).
  3. **RiskVision Cloud:** Importa os riscos prioritários mapeados, criticidade, score de exposição e planos de mitigação.
* **Mesa de Calibragem Comercial (Draft):** Permite aplicar gordura de segurança no prazo (em semanas), conceder descontos ou margens percentuais (`%`), filtrar riscos exibidos ao cliente e salvar revisões (`v1.0`, `v2.0`) no histórico privado.

---

## 🧩 Arquitetura Modular (Hub & Spokes)

* **🟠 Módulo 1 — Sizing & Cronograma (`Function Point Estimator`):** Importação de JSON ou preenchimento manual de Pontos de Função (IFPUG/NESMA), horas estimadas, stack tecnológica e cronograma por fases.
* **🟢 Módulo 2 — Cloud FinOps & TCO (`Cloud Sizing Estimator`):** Integração de topologia dimensionada (AWS/Azure/GCP), custo mensal em BRL e projeção de investimento em 12 meses.
* **🔴 Módulo 3 — Governança de Riscos (`RiskVision Cloud`):** Importação e edição dinâmica de riscos prioritários, níveis de criticidade e planos de mitigação.
* **⚖️ Mesa de Calibragem Comercial:** Ajuste fino de prazo técnico base, gordura de segurança (semanas), valor base, descontos/margens percentuais e condições de pagamento.

---

## 🔐 Segurança & Motor de Documentos

* **Controle de Acesso (RBAC):**
  * **Modo Demonstração (Portfólio):** Permite que recrutadores e clientes testem o fluxo completo com massa de dados fictícia em memória, sem acessar ou gravar dados reais.
  * **Acesso Privado (Consultor):** Login protegido com hash `PBKDF2-HMAC-SHA256`, cadastro restrito por Código Mestre de Autorização e persistência em **Turso Edge / SQLite**.
* **Geração Dinâmica em PDF (`ReportLab`):** Construção programática de propostas executivas com identidade visual padronizada, tabelas responsivas, gráficos vetoriais e histórico completo para reemissão de revisões (`v1.0`, `v2.0`).

---

## 🛠️ Stack Tecnológica

* **Frontend & Orquestração:** Python 3, Streamlit
* **Banco de Dados:** Turso Edge (libSQL) / SQLite
* **Motor de PDF:** ReportLab
* **Segurança:** Criptografia de credenciais (`PBKDF2-HMAC-SHA256`) & `st.secrets`

---

## 🚀 Como Executar Localmente

1. **Clone o repositório:**
   ```bash
   git clone https://github.com
   cd proposal-studio
   ```

2. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure as variáveis secretas:**
   Crie o arquivo `.streamlit/secrets.toml` na raiz do projeto com as credenciais do banco de dados e o código mestre de cadastro.

4. **Inicie a aplicação:**
   ```bash
   streamlit run app.py
   ```

---

## 👤 Autor

**Ricardo Missaglia** — Consultor de Transformação Digital, Automação, Cloud FinOps & Gestão de Projetos  
* **Portfólio:** [itrustyou.com.br](https://itrustyou.com.br)  
* **LinkedIn:** [https://linkedin.com](https://www.linkedin.com/in/ricardo-sergio-missaglia-7ab478450/)

