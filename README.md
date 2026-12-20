# cyber-arch-copilot

![copilot-studio](https://img.shields.io/badge/Copilot%20Studio-Pattern%20%2B%20Flows-5B5FC7) ![power-automate](https://img.shields.io/badge/Power%20Automate-2%20Cloud%20Flows-0066CC) ![python](https://img.shields.io/badge/python-3.9%2B%20stdlib-blue) ![tests](https://img.shields.io/badge/tests-24%20passing-brightgreen) ![license](https://img.shields.io/badge/license-MIT-lightgrey)

**Lingua / Language:** [Italiano](#italiano) · [English](#english)

> **Disclaimer (IT/EN):** Progetto personale di portfolio non affiliato a Microsoft, OWASP, NIST o CIS. Questo repository fornisce un **architecture pattern documentato + API/motore deterministico Python (solo stdlib)** — **non** include export Power Platform (`.zip`) né YAML importabili di Copilot Studio. Le schermate di Teams, Copilot Studio e Power Automate sono **mockup/ricostruzioni demo pulite e anonimizzate** basate sull'architettura del PoC, popolate con dati **interamente sintetici** (`Demo Shop`, `demo-env`, `REQ-2026-0042`, indirizzi `*.example`) e risultati **reali** del motore Python (`examples/sample_architecture.txt`). Il **Custom Connector OpenAPI non è stato testato live in un tenant Copilot Studio**. Nessun logo aziendale, nome reale, email interna o ID tenant è presente nel repository.
> *Personal portfolio project not affiliated with Microsoft, OWASP, NIST, or CIS. This repository provides a **documented architecture pattern + stdlib-only deterministic Python engine/API** — it does **not** include Power Platform `.zip` exports or importable Copilot Studio YAML. Teams, Copilot Studio, and Power Automate screenshots are clean, anonymized mockups/reconstructions based on the PoC architecture, using 100% synthetic data and real outputs from the Python engine. The **OpenAPI Custom Connector has not been tested live in a Copilot Studio tenant**. No corporate logos, real names, internal emails, or tenant IDs are included.*

---

# Italiano

## Indice
1. [Cos'è e che problema risolve](#cosè-e-che-problema-risolve) · 2. [Schermate Chatbot, Copilot Studio e Power Automate](#schermate-chatbot-copilot-studio-e-power-automate) · 3. [Architettura](#architettura) · 4. [Le tre modalità conversazionali](#le-tre-modalità-conversazionali) · 5. [Knowledge Base e flussi Power Automate](#knowledge-base-e-flussi-power-automate) · 6. [Estensione Python / API REST](#estensione-python--api-rest) · 7. [Sicurezza, governance e human-in-the-loop](#sicurezza-governance-e-human-in-the-loop) · 8. [Struttura repo](#struttura-repo) · 9. [Fonti pubbliche](#fonti-pubbliche) · 10. [Contatti](#contatti) · 11. [Licenza](#licenza)

## Cos'è e che problema risolve
Le revisioni di sicurezza architetturali partono spesso da email non strutturate, template inviati a mano e checklist applicate manualmente: un processo lento, poco ripetibile e soggetto a dimenticanze.

**`cyber-arch-copilot` fornisce un architecture pattern documentato + API/motore deterministico Python (solo stdlib)** per un chatbot basato su Microsoft Copilot Studio e Power Automate (non include export Power Platform `.zip` né YAML Copilot Studio; le schermate sono mockup/ricostruzioni anonimizzate), pensato per guidare richiedenti e architetti in linguaggio naturale in Microsoft Teams (o via web):
* raccoglie in chat tutte le informazioni obbligatorie di intake (**Modalità A — Triage**);
* automatizza la preparazione e l'invio dei template pertinenti via **Power Automate** (`PrepareTemplates`);
* valida la Flows Table compilata, interroga la **Knowledge Base storica** e produce un **Pre-Review Report** con flag di rischio e domande aperte (**Modalità B — Quick Review**);
* invia al pool di architetti una **Adaptive Card interattiva** su Teams per la presa in carico tracciata (`NotifyArchitect`);
* risponde in sola lettura sullo stato di avanzamento della review (**Modalità C — Status Lookup**).

Il repository include inoltre un **motore deterministico Python (solo stdlib)** esposto tramite API HTTP (`POST /review`) e CLI, collegabile come **Custom Connector OpenAPI** a Copilot Studio per rendere i controlli di base (`CAC-*`) riproducibili e verificabili. La validazione tecnica e la decisione finale restano **sempre in capo a un architetto umano**.

## Schermate Chatbot, Copilot Studio e Power Automate

### 1. Chat Copilot — Triage Guidato (Modalità A)
Conversazione in linguaggio naturale stile Microsoft Teams / Copilot Studio: raccolta progressiva delle aree obbligatorie, verifica duplicati in Knowledge Base, gestione esplicita dei `TBD` e invio automatico dei template condizionali (`Flows Table v2.1`, `SSO Questionnaire`, `SSDLC Checklist`).

![Chat Copilot — Modalità A: Triage Guidato](docs/img/01-copilot-chat-triage.png)

### 2. Chat Copilot — Quick Review con output reale del motore (Modalità B)
L'utente avvia `quick review Demo Shop` e carica la Flows Table compilata. Il chatbot valida i campi, interroga la KB e richiama `POST /review` sul motore Python: i finding `CAC-*`, le evidenze, i riferimenti ai framework e le 4 domande aperte mostrati nella card provengono dall'esecuzione reale su `examples/sample_architecture.txt`.

![Chat Copilot — Modalità B: Quick Review](docs/img/02-copilot-chat-review.png)

> *Nota illustrativa UI:* nella tabella `1. FLOWS ANALYZED` la voce `Review key rotation` su `api -> pay_gateway` è una **nota illustrativa UI** (non emessa da `engine.py`/`controls.json`, che produce esattamente `4 FAIL`, `5 PASS`, `4 OPEN`).

### 3. Configurazione Microsoft Copilot Studio (anonimizzata)
Vista authoring dell'agente `CyberArch Reviewer`: modello (`GPT-5 Auto, preview`), istruzioni di sistema con guardrail anti-allucinazione e regole `F01–F13` integrate, 5 topic (`Quick_Review`, `Triage_Intake`, `Status_Lookup`, topic di sistema), 3 fogli Knowledge Base (`Reviews`, `Remarks`, `Guidelines` — conteggi `40+`, `19+`, `29` indicativi e anonimizzati di riferimento del PoC), 7 strumenti del PoC (incluso il connettore `ReadTriageFlags` disabilitato e il sub-agente `PMO Tracking Agent`) più il connettore di estensione `CyberArchReviewAPI` (`POST /review`, **non testato live in un tenant Copilot Studio**).

![Configurazione Microsoft Copilot Studio](docs/img/03-copilot-studio-config.png)

### 4. Flussi Power Automate & Adaptive Card Teams (anonimizzati)
Designer del flusso **`NotifyArchitect`** (9 passaggi: trigger da Copilot Studio → `Parse JSON` → iterazione parallela su `flags` e `recommendations` → `Compose` → Adaptive Card Teams con attesa risposta *"Take Ownership"* → condizione → riga Excel di tracking + email Outlook + conferma canale Teams), affiancato dall'anteprima della card e dal riepilogo a 6 passaggi del flusso **`PrepareTemplates`**.

![Flussi Power Automate e Adaptive Card Teams](docs/img/04-power-automate-flow.png)

## Architettura

```mermaid
flowchart LR
    U[Utente / Architetto<br/>Teams o Web Chat] --> CS[Microsoft Copilot Studio<br/>Topic · Guardrail · GPT-5 Auto]
    CS --> PA1[Power Automate<br/>PrepareTemplates]
    CS --> KB[(SharePoint / Excel KB<br/>Reviews · Remarks · Guidelines)]
    CS --> PMO[Connected Agent<br/>PMO Tracking · read-only]
    CS -->|Custom Connector POST /review| API[Motore Python stdlib<br/>server.py · controlli CAC-*]
    CS --> PA2[Power Automate<br/>NotifyArchitect]
    PA1 --> OL[Outlook<br/>Template Drafts]
    PA2 --> TC[Teams Adaptive Card<br/>Take Ownership]
    TC --> TR[(Tracking Excel<br/>+ Email Brief)]
```

## Le tre modalità conversazionali
Documentazione dettagliata in [`docs/copilot-studio/`](docs/copilot-studio/README.md):
* **Modalità A — Triage Automatico**: verifica duplicati in KB, raccoglie una domanda alla volta tutte le aree obbligatorie (descrizione, sponsor, divisione, deadline, impatto business, SaaS, SSO, sviluppo custom), converte eventuali *"Don't know"* in `TBD` e invoca `PrepareTemplates`. *(Nota sul perimetro: non viene assunta l'ingestione automatica degli allegati via mailbox; l'utente carica la Flows Table compilata in chat).*
* **Modalità B — Quick Review (Pre-Review)**: classifica i campi critici della Flows Table (`BLANK`, `TBD`, `INSUFFICIENT` → stop e richiesta correzioni; `WARNING` → chiarimento), interroga le 3 viste KB e il motore deterministico (`POST /review`), generando un report strutturato con valutazione preliminare non vincolante (`Proceed`, `Proceed with observations`, `Requires clarification`, `Reject`).
* **Modalità C — Status Lookup (sola lettura)**: consulta prima gli esiti definitivi nella KB storica (`Approved`, `Approved with observations`, `Rejected`); in assenza di esito finale interroga in sola lettura il sub-agente PMO collegato senza inventare date o decisioni.

## Knowledge Base e flussi Power Automate
* **Knowledge Base strutturata (`reviews_knowledge.xlsx`, cifre indicative anonimizzate di riferimento del PoC)**:
  * `Reviews` (40+ review storiche indicizzate)
  * `Remarks` (19+ osservazioni granulari per categoria e severità)
  * `Guidelines` (29 linee guida trasversali: API, Secrets, Crypto, IAM, Network, SSDLC, TPRM, Privacy)
* **Flussi Power Automate**:
  * `PrepareTemplates`: prepara la `Flows Table v2.1` in `/draft/` (sempre), valuta le condizioni `SSO`, `SaaS` e `SSDLC`, allega i questionari pertinenti e invia la mail tramite Outlook.
  * `NotifyArchitect`: esegue parsing JSON, formatta flag e raccomandazioni, invia la Adaptive Card al pool di architetti, gestisce il click *"Take Ownership"*, registra l'assegnazione e invia brief email + conferma sul canale Teams. *(Timeout, retry e lock concorrente sono evidenziati come punti di hardening pre-produzione).*

## Estensione Python / API REST
Il motore deterministico (`src/cyber_arch_copilot/`) non ha dipendenze esterne (solo stdlib Python ≥ 3.9), espone `GET /health` e `POST /review` (con `X-API-Key` opzionale via `CAC_API_KEY`) e mappa in modo indicativo 13 controlli `CAC-*` su OWASP ASVS, NIST CSF 2.0, NIST SP 800-53 Rev. 5 e CIS Controls v8.

```bash
export PYTHONPATH=src
export CAC_API_KEY="chiave-segreta-opzionale"
python3 -m cyber_arch_copilot serve --host 127.0.0.1 --port 8080
```

> *Nota runtime:* il **Custom Connector OpenAPI non è stato testato live in un tenant Copilot Studio**.

Per i comandi CLI, gli esempi `curl`, il formato input DSL e gli screenshot da terminale (incluso `docs/img/06-conversation-example.png`, con etichette UI IT e titoli/domande EN da `controls.json`) consulta l'appendice tecnica: **[`docs/cli.md`](docs/cli.md)**.
Test automatici: `/usr/bin/python3 -I -m unittest -v` (24 test superati).

## Sicurezza, governance e human-in-the-loop
* **Solo pre-review assistita**: il chatbot non approva né rifiuta mai autonomamente un progetto; l'architetto umano conferma o scarta ogni flag.
* **Anti-allucinazione**: divieto esplicito di inventare progetti simili, date, stati o raccomandazioni assenti dalla KB; distinzione netta tra dati utente, flag automatici e match storici.
* **Privacy del pool**: il nome dell'architetto non viene comunicato prima della presa in carico confermata.
* **Motore deterministico e sicuro**: `serve` lega su `127.0.0.1` di default, confronta `X-API-Key` in constant-time, non salva segreti nel codice ed è completamente idempotente. Un layer LLM opzionale riceve solo i findings e non decide mai esiti o severità.

## Struttura repo
```text
docs/
  copilot-studio/   # README, topic/istruzioni, esempi conversazionali
  img/              # 01..04 schermate Copilot/Studio/Power Automate (+ appendice CLI)
  architecture.md   # Schema motore Python
  integration.md    # API HTTP + adapter Notifier
  cli.md            # Appendice tecnica CLI, API e screenshot terminale
src/cyber_arch_copilot/   # engine, model, server, report, integrations, llm, cli, controls.json
examples/sample_architecture.txt
tests/test_all.py  test_server.py
```

## Fonti pubbliche
* OWASP ASVS: https://owasp.org/www-project-application-security-verification-standard/
* NIST CSF 2.0: https://www.nist.gov/cyberframework
* NIST SP 800-53 Rev. 5: https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
* CIS Controls v8: https://www.cisecurity.org/controls/v8

I controlli sono una sintesi originale; le mappature sono indicative e non costituiscono un crosswalk ufficiale.

## Contatti
Per maggiori informazioni: **luigidm91@gmail.com**

## Licenza
MIT (vedi `LICENSE`). Progetto personale di portfolio scritto da zero da documentazione pubblica.

---

# English

## Table of contents
1. [What it is & problem solved](#what-it-is--problem-solved) · 2. [Chatbot, Copilot Studio & Power Automate Screenshots](#chatbot-copilot-studio--power-automate-screenshots) · 3. [Architecture](#architecture-1) · 4. [Three conversational modes](#three-conversational-modes) · 5. [Knowledge Base & Power Automate flows](#knowledge-base--power-automate-flows) · 6. [Python Engine / REST API Extension](#python-engine--rest-api-extension) · 7. [Security, governance & human-in-the-loop](#security-governance--human-in-the-loop) · 8. [Repo layout](#repo-layout) · 9. [Public sources](#public-sources) · 10. [Contacts](#contacts) · 11. [License](#license)

## What it is & problem solved
Security architecture reviews commonly start from unstructured emails, manually sent spreadsheets, and ad-hoc checklists: slow, inconsistent, and error-prone.

**`cyber-arch-copilot` provides a documented architecture pattern + deterministic stdlib-only Python engine/API** for a Microsoft Copilot Studio and Power Automate chatbot (no Power Platform `.zip` exports or importable Copilot Studio YAML are included; UI screenshots are anonymized mockups/reconstructions), enabling requestors and architects to run intake and pre-reviews in natural language in Microsoft Teams (or web chat):
* guides requestors through mandatory intake areas one question at a time (**Mode A — Triage**);
* automates template preparation and email dispatch via **Power Automate** (`PrepareTemplates`);
* validates uploaded Flows Tables, queries historical **Knowledge Base** sheets, and generates a structured **Pre-Review Report** with risk indicators and open questions (**Mode B — Quick Review**);
* notifies the architect pool via an interactive **Teams Adaptive Card** with tracked ownership (`NotifyArchitect`);
* answers read-only review status queries (**Mode C — Status Lookup**).

A companion **stdlib-only Python deterministic engine** (`POST /review` HTTP API + CLI) can be connected to Copilot Studio via an **OpenAPI Custom Connector** for reproducible `CAC-*` checks. Final technical validation and sign-off always remain with a **human security architect**.

## Chatbot, Copilot Studio & Power Automate Screenshots

### 1. Copilot Chat — Guided Triage (Mode A)
![Copilot Chat — Mode A: Guided Triage](docs/img/01-copilot-chat-triage.png)

### 2. Copilot Chat — Quick Review Backed by Real Engine Output (Mode B)
All `CAC-*` findings, evidence, framework references, and 4 open questions shown in the chat card come from running the Python engine on synthetic `examples/sample_architecture.txt`.

![Copilot Chat — Mode B: Quick Review](docs/img/02-copilot-chat-review.png)

> *Illustrative UI note:* in table `1. FLOWS ANALYZED`, the label `Review key rotation` on `api -> pay_gateway` is an **illustrative UI annotation** (not emitted by `engine.py`/`controls.json`, which outputs `4 FAIL`, `5 PASS`, `4 OPEN`).

### 3. Microsoft Copilot Studio Configuration (Anonymized)
Authoring overview of `CyberArch Reviewer`: model (`GPT-5 Auto, preview`), system instructions with guardrails and embedded `F01–F13` rules, 5 topics, 3 KB Excel sheets (`40+`, `19+`, `29` are indicative anonymized reference figures from the PoC), 7 PoC tools (including disabled `ReadTriageFlags` and connected `PMO Tracking Agent`), plus the `CyberArchReviewAPI` (`POST /review`) extension connector (**not tested live in a Copilot Studio tenant**).

![Microsoft Copilot Studio Configuration](docs/img/03-copilot-studio-config.png)

### 4. Power Automate Flows & Teams Adaptive Card (Anonymized)
9-step `NotifyArchitect` cloud flow designer, Teams Adaptive Card preview (*"Take Ownership"*), and 6-step `PrepareTemplates` companion flow summary.

![Power Automate Flows and Teams Adaptive Card](docs/img/04-power-automate-flow.png)

## Architecture
See the Mermaid diagram in the Italian section (`Teams / Web Chat → Copilot Studio → Power Automate / SharePoint KB / PMO Agent / Python POST /review API`).

## Three conversational modes
Detailed docs in [`docs/copilot-studio/`](docs/copilot-studio/README.md):
* **Mode A — Guided Triage**: checks for KB duplicates, collects mandatory intake areas one question at a time, maps *"Don't know"* to `TBD`, and invokes `PrepareTemplates`. *(Process boundary: automatic mailbox attachment ingestion is not assumed — users upload the completed Flows Table in chat.)*
* **Mode B — Quick Review**: validates flow fields (`BLANK`, `TBD`, `INSUFFICIENT` → stop & fix; `WARNING` → clarify), queries KB sources and `POST /review`, and outputs an advisory Pre-Review Report (`Proceed`, `Proceed with observations`, `Requires clarification`, `Reject`).
* **Mode C — Status Lookup (Read-Only)**: returns final outcomes from the KB first; otherwise queries the connected PMO sub-agent read-only without inventing dates or decisions.

## Knowledge Base & Power Automate flows
* **Knowledge Base (`reviews_knowledge.xlsx`, indicative anonymized reference figures from the PoC)**: `Reviews` (40+ historical reviews), `Remarks` (19+ categorized observations), `Guidelines` (29 cross-domain guidelines).
* **Power Automate flows**: `PrepareTemplates` (6-step conditional template preparation + Outlook delivery) and `NotifyArchitect` (9-step JSON parsing, parallel flag/recommendation formatting, Teams Adaptive Card ownership claim, tracking row, email brief, and channel confirmation). Production hardening items (timeouts, retries, concurrent-claim locking) are noted transparently.

## Python Engine / REST API Extension
Stdlib-only Python (>= 3.9) service exposing `GET /health` and `POST /review` (optional `X-API-Key` via `CAC_API_KEY`) with 13 deterministic `CAC-*` controls mapped indicatively to OWASP ASVS, NIST CSF 2.0, NIST SP 800-53 r5, and CIS Controls v8.

```bash
export PYTHONPATH=src
export CAC_API_KEY="optional-shared-secret"
python3 -m cyber_arch_copilot serve --host 127.0.0.1 --port 8080
```

> *Runtime note:* the **OpenAPI Custom Connector has not been tested live in a Copilot Studio tenant**.

CLI commands, `curl` examples, DSL input syntax, and terminal captures (including `docs/img/06-conversation-example.png`, which pairs IT UI labels with EN rule titles/questions from `controls.json`) live in the technical appendix: **[`docs/cli.md`](docs/cli.md)**.
Tests: `/usr/bin/python3 -I -m unittest -v` (24 passing).

## Security, governance & human-in-the-loop
* **Advisory pre-review only**: no autonomous approval or rejection; human architects validate every indicator.
* **Grounded responses**: never invents similar projects, dates, statuses, or KB guidance; separates user facts, automatic flags, and historical matches.
* **Architect privacy**: assigned architect name is not disclosed before confirmed ownership.
* **Safe deterministic backend**: binds `127.0.0.1` by default, constant-time `X-API-Key` check, env-only secrets, fully idempotent; optional LLM receives findings only and never sets outcomes or severities.

## Repo layout
See the directory tree in the Italian section.

## Public sources
OWASP ASVS, NIST CSF 2.0, NIST SP 800-53 r5, CIS Controls v8 (URLs above). Controls are an original synthesis; mappings are indicative, not an official crosswalk.

## Contacts
For further information: **luigidm91@gmail.com**

## License
MIT (see `LICENSE`). Personal portfolio project written from scratch from public documentation.
