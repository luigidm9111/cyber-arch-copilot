# cyber-arch-copilot

![python](https://img.shields.io/badge/python-3.9%2B-blue) ![deps](https://img.shields.io/badge/dependencies-stdlib%20only-green) ![tests](https://img.shields.io/badge/tests-24%20passing-brightgreen) ![license](https://img.shields.io/badge/license-MIT-lightgrey)

**Lingua / Language:** [Italiano](#italiano) · [English](#english)

---

# Italiano

## Indice
1. [Problema risolto](#problema-risolto) · 2. [Cosa fa l'agente](#cosa-fa-lagente) · 3. [Architettura](#architettura) · 4. [Installazione](#installazione) · 5. [Uso (CLI e API HTTP)](#uso-cli-e-api-http) · 6. [Pattern Copilot Studio](#pattern-copilot-studio) · 7. [Formato input](#formato-input) · 8. [Output di esempio](#output-di-esempio) · 9. [Estendere](#estendere) · 10. [Sicurezza, dry-run, idempotenza, audit](#sicurezza-dry-run-idempotenza-audit) · 11. [Struttura repo](#struttura-repo) · 12. [Fonti pubbliche](#fonti-pubbliche) · 13. [Contatti](#contatti) · 14. [Licenza](#licenza)

## Problema risolto
Le revisioni di sicurezza architetturali partono quasi sempre da email non strutturate, template distribuiti a mano e checklist applicate manualmente: un processo lento, poco ripetibile e soggetto a dimenticanze. `cyber-arch-copilot` combina un **pattern conversazionale da assistente (stile Copilot Studio)** per il triage iniziale con un **motore deterministico Python** esposto via CLI e API HTTP (`serve`), applicando controlli mappati (in modo indicativo) su OWASP ASVS, NIST CSF 2.0, NIST SP 800-53 r5 e CIS Controls v8. Il risultato produce esiti **pass / fail / open**, raccomandazioni e **domande aperte** per tutto cio' che non e' dichiarato, mantenendo la validazione finale in capo a un architetto umano.

## Cosa fa l'agente
Il flusso documentato in [docs/copilot-studio/](docs/copilot-studio/README.md) copre tre scenari operativi:
* **Modalita' A — Triage guidato**: raccoglie una domanda alla volta le aree informative obbligatorie (progetto, contesto, sponsor, divisione, deadline, impatto business, uso SaaS/SSO/sviluppo custom), converte eventuali incertezze in `TBD`, verifica duplicati in Knowledge Base e invia automaticamente i template richiesti prima dell'upload della tabella flussi.
* **Modalita' B — Quick Review (Pre-Review)**: valida i campi della tabella flussi (`BLANK`, `TBD`, `INSUFFICIENT`, `WARNING` — fermandosi se mancano dati critici), consulta le Knowledge Source storiche (review passate, linee guida, osservazioni) e invoca `POST /review` sul motore deterministico Python per generare un report strutturato con rischi preliminari e domande aperte per l'architetto.
* **Modalita' C — Status Lookup (sola lettura)**: verifica in Knowledge Base eventuali esiti gia' registrati o interroga in sola lettura un sub-agente di tracking senza inventare date o stati.

Un layer AI opzionale puo' riassumere i findings, ma **non decide mai** esiti, severita' o approvazioni finali.

## Architettura
```mermaid
flowchart LR
    U[Utente in Chat / Copilot Studio] -->|triage & quick review| CS[Agente Conversazionale<br/>Topic + Guardrail + KB]
    CS -->|POST /review| API[HTTP Server stdlib<br/>server.py]
    IN[descrizione architettura CLI] --> P[parser DSL]
    API --> P
    P --> M[modello]
    M --> D[diagramma Mermaid]
    M --> E[rule engine deterministico]
    CT[(controls.json)] --> E
    E --> R[report Markdown / JSON]
    E -. solo findings .-> AI[LLM opzionale, API OpenAI-compatibile] -.-> R
    R --> API
    R --> N[Notifier: stdout / webhook]
    R --> X[exit code --fail-on]
```

## Installazione
Solo libreria standard Python (>= 3.9), nessun pacchetto da installare e nessun virtualenv:
```bash
git clone <url-del-repo> cyber-arch-copilot && cd cyber-arch-copilot
export PYTHONPATH=src
python3 -m cyber_arch_copilot list-controls
```

## Uso (CLI e API HTTP)
```bash
# CLI locale
python3 -m cyber_arch_copilot list-controls
python3 -m cyber_arch_copilot review  examples/sample_architecture.txt --no-ai
python3 -m cyber_arch_copilot review  examples/sample_architecture.txt --format json --fail-on high --no-ai
python3 -m cyber_arch_copilot review  examples/sample_architecture.txt --framework nist_800_53 --output report.md --no-ai
python3 -m cyber_arch_copilot diagram examples/sample_architecture.txt

# Servizio HTTP stdlib per connettori / azioni agente (POST /review, GET /health)
export CAC_API_KEY="chiave-segreta-opzionale"
python3 -m cyber_arch_copilot serve --host 127.0.0.1 --port 8080
```
Chiamata di esempio verso l'API HTTP:
```bash
curl -s -X POST http://127.0.0.1:8080/review \
  -H "Content-Type: application/json" -H "X-API-Key: $CAC_API_KEY" \
  -d '{"architecture":"system: Demo
component web [webapp] internet_facing=true waf=false
flow user -> web protocol=https auth=none","format":"md"}'
```
Opzioni di `review`: `--controls` (file JSON di controlli personalizzati), `--framework`, `--format md|json`, `--output`, `--no-ai`, `--fail-on low|medium|high|critical` (exit 1 se c'e' un fail di severita' >= soglia), `--notify stdout|webhook` (`WEBHOOK_URL`). Layer AI: `LLM_API_BASE`, `LLM_API_KEY`, `LLM_MODEL`.

### Esempio di conversazione (resa dal motore)
Screenshot HTML generato dagli output **reali** di `POST /review` su `examples/sample_architecture.txt` (non e' una schermata dell'interfaccia Copilot Studio):

![Esempio di conversazione (resa dal motore)](docs/img/06-conversation-example.png)

### Screenshot CLI e test (output reale dei comandi)
Elenco controlli:

![list-controls](docs/img/01-list-controls.png)

Review (exit 1 per `--fail-on high`):

![review](docs/img/02-review.png)

Diagramma Mermaid generato:

![diagram](docs/img/03-diagram-json.png)

Report Markdown renderizzato:

![report](docs/img/04-report-rendered.png)

Test:

![tests](docs/img/05-tests.png)

## Pattern Copilot Studio
La documentazione completa del layer conversazionale si trova in [`docs/copilot-studio/`](docs/copilot-studio/README.md):
* [Architettura conversazionale, Knowledge Source, azioni/connettori e integrazione API HTTP](docs/copilot-studio/README.md)
* [Topic e istruzioni di sistema (template generico + guardrail)](docs/copilot-studio/topics-and-instructions.md)
* [Esempi di conversazione sintetica (Triage, Quick Review, Status)](docs/copilot-studio/conversations.md)

## Formato input
Una riga per elemento; `#` per i commenti. Dati interamente inventati (`examples/sample_architecture.txt`):
```text
system: Demo Shop
component web [webapp] internet_facing=true waf=false
component orders_db [datastore] encryption_at_rest=true internet_facing=false backup=unknown
flow user -> web protocol=https auth=none
flow api -> orders_db protocol=tls auth=mtls
setting mfa=true
setting secrets_manager=false
```
Un attributo non dichiarato (o `unknown`) produce un esito `open` con una domanda, non un `pass`.

## Output di esempio
```text
Summary: fail=4, pass=5, unknown=4
| CAC-AUTH-02 Authenticated service-to-service flows | high | FAIL | user->web: auth=none |
| CAC-NET-02 Data stores not exposed to the internet | critical | PASS | 1 element(s) checked |
| CAC-REC-01 Backups for data stores | medium | OPEN | orders_db: attribute 'backup' not stated |
```

## Estendere
**Nuovo controllo**: aggiungere un oggetto a un file JSON (stessa struttura di `data/controls.json`) e passarlo con `--controls`:
```json
{"controls": [{"id": "ORG-01", "title": "Restore tested", "severity": "medium",
  "rule": {"scope": "setting", "attr": "restore_tested", "op": "is_true"},
  "refs": {"cis_v8": ["11.5"]}}]}
```
**Nuovo canale di notifica (adapter)**: sottoclasse di `Notifier` in `integrations.py`:
```python
from cyber_arch_copilot.integrations import Notifier

class TicketNotifier(Notifier):
    def send(self, title, body, payload=None):
        ...  # crea un ticket / invia un messaggio con title, body, payload (summary)
```
Poi aggiungerlo alle scelte `--notify` in `cli.py`.

## Sicurezza, dry-run, idempotenza, audit
* Il tool e' **di sola lettura**: non modifica nulla e non apre connessioni se non richieste esplicitamente (LLM / webhook); il server `serve` lega su `127.0.0.1` per default e supporta `X-API-Key` (`CAC_API_KEY`, confronto constant-time).
* **Idempotente**: stesso input e stessi controlli = stesso report (motore deterministico; AI escludibile con `--no-ai`).
* L'AI riceve solo i findings e non decide esiti ne' severita'; un errore dell'AI non blocca il risultato deterministico.
* Nessun segreto nel codice: chiavi solo da variabili d'ambiente.
* Tracciabilita': ogni finding riporta evidenza, severita' e riferimenti ai framework; `--fail-on` rende l'esito verificabile in pipeline.

## Struttura repo
```text
src/cyber_arch_copilot/  cli.py  server.py  model.py (parser+mermaid)  engine.py
                         report.py  integrations.py  llm.py  prompts.py  data/controls.json
examples/sample_architecture.txt
docs/  architecture.md  integration.md  copilot-studio/*.md  img/*.png
tests/ test_all.py  test_server.py
```
Test: `/usr/bin/python3 -I -m unittest -v`

## Fonti pubbliche
* OWASP ASVS: https://owasp.org/www-project-application-security-verification-standard/
* NIST CSF 2.0: https://www.nist.gov/cyberframework
* NIST SP 800-53 Rev. 5: https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
* CIS Controls v8: https://www.cisecurity.org/controls/v8

I controlli sono una sintesi originale; le mappature sono indicative e non costituiscono un crosswalk ufficiale.

## Contatti
Per maggiori informazioni scrivere via mail.

## Licenza
MIT (vedi `LICENSE`). Progetto personale di portfolio scritto da zero da documentazione pubblica.

---

# English

## Table of contents
1. [Problem solved](#problem-solved) · 2. [What the agent does](#what-the-agent-does) · 3. [Architecture](#architecture-1) · 4. [Installation](#installation-1) · 5. [Usage (CLI and HTTP API)](#usage-cli-and-http-api) · 6. [Copilot Studio pattern](#copilot-studio-pattern) · 7. [Input format](#input-format) · 8. [Sample output](#sample-output) · 9. [Extending](#extending-1) · 10. [Safety, dry-run, idempotency, audit](#safety-dry-run-idempotency-audit) · 11. [Repo layout](#repo-layout) · 12. [Public sources](#public-sources) · 13. [Contacts](#contacts) · 14. [License](#license)

## Problem solved
Architecture security reviews usually start from unstructured emails, manually distributed templates and hand-applied checklists: slow, hard to repeat, with forgotten attributes. `cyber-arch-copilot` pairs a **Copilot Studio-style conversational triage pattern** with a **deterministic Python engine** exposed via CLI and HTTP API (`serve`), applying controls mapped (indicatively) to OWASP ASVS, NIST CSF 2.0, NIST SP 800-53 r5 and CIS Controls v8. It outputs **pass / fail / open** results, recommendations and **open questions** for every unstated attribute while keeping final sign-off strictly with a human architect.

## What the agent does
The conversational workflow documented in [docs/copilot-studio/](docs/copilot-studio/README.md) supports three scenarios:
* **Mode A — Guided Triage**: collects mandatory project areas one question at a time (name, scope, sponsor, division, target date, business-blocking impact, SaaS/SSO/custom dev), converts unknowns to `TBD`, checks for duplicate historical entries, and triggers template delivery before receiving the completed flow table.
* **Mode B — Quick Review (Pre-Review)**: validates flow fields (`BLANK`, `TBD`, `INSUFFICIENT`, `WARNING` — halting on critical gaps), queries historical knowledge datasets (past reviews, guidelines, observations), and calls `POST /review` on the deterministic Python engine to produce a structured pre-review report and open questions.
* **Mode C — Status Lookup (Read-Only)**: returns recorded outcomes from the Knowledge Base or delegates read-only to a connected tracking sub-agent without inventing dates or statuses.

An optional AI layer can summarise findings; it **never** decides outcomes, severities, or approvals.

## Architecture
```mermaid
flowchart LR
    U[Chat User / Copilot Studio] -->|triage & quick review| CS[Conversational Agent<br/>Topics + Guardrails + KB]
    CS -->|POST /review| API[Stdlib HTTP Server<br/>server.py]
    IN[CLI architecture description] --> P[DSL parser]
    API --> P
    P --> M[model]
    M --> D[Mermaid diagram]
    M --> E[deterministic rule engine]
    CT[(controls.json)] --> E
    E --> R[Markdown / JSON report]
    E -. findings only .-> AI[optional LLM, OpenAI-compatible API] -.-> R
    R --> API
    R --> N[Notifier: stdout / webhook]
    R --> X[--fail-on exit code]
```

## Installation
Python standard library only (>= 3.9): nothing to install, no virtualenv.
```bash
git clone <repo-url> cyber-arch-copilot && cd cyber-arch-copilot
export PYTHONPATH=src
python3 -m cyber_arch_copilot list-controls
```

## Usage (CLI and HTTP API)
```bash
# Local CLI
python3 -m cyber_arch_copilot list-controls
python3 -m cyber_arch_copilot review  examples/sample_architecture.txt --no-ai
python3 -m cyber_arch_copilot review  examples/sample_architecture.txt --format json --fail-on high --no-ai
python3 -m cyber_arch_copilot review  examples/sample_architecture.txt --framework nist_800_53 --output report.md --no-ai
python3 -m cyber_arch_copilot diagram examples/sample_architecture.txt

# Stdlib HTTP server for agent connectors / actions (POST /review, GET /health)
export CAC_API_KEY="optional-shared-secret"
python3 -m cyber_arch_copilot serve --host 127.0.0.1 --port 8080
```
`review` options: `--controls` (custom controls JSON), `--framework`, `--format md|json`, `--output`, `--no-ai`, `--fail-on low|medium|high|critical` (exit 1 on a failure at or above the threshold), `--notify stdout|webhook` (`WEBHOOK_URL`). AI layer: `LLM_API_BASE`, `LLM_API_KEY`, `LLM_MODEL`.

Conversation example rendered in HTML from **real** `POST /review` output (`Esempio di conversazione (resa dal motore)` — not a Copilot Studio UI screenshot): `docs/img/06-conversation-example.png`. CLI and test screenshots: `docs/img/01-list-controls.png` .. `05-tests.png`.

![Esempio di conversazione (resa dal motore)](docs/img/06-conversation-example.png)

## Copilot Studio pattern
Full documentation for the conversational layer lives in [`docs/copilot-studio/`](docs/copilot-studio/README.md):
* [Conversational flow, Knowledge Sources, generic connectors, and HTTP API integration](docs/copilot-studio/README.md)
* [Topics and generic system instructions + guardrails](docs/copilot-studio/topics-and-instructions.md)
* [Synthetic conversation examples (Triage, Quick Review, Status)](docs/copilot-studio/conversations.md)

## Input format
One element per line; `#` for comments. Entirely invented data (`examples/sample_architecture.txt`):
```text
system: Demo Shop
component web [webapp] internet_facing=true waf=false
component orders_db [datastore] encryption_at_rest=true internet_facing=false backup=unknown
flow user -> web protocol=https auth=none
setting mfa=true
```
An unstated (or `unknown`) attribute yields an `open` outcome with a question, never a silent `pass`.

## Sample output
```text
Summary: fail=4, pass=5, unknown=4
| CAC-AUTH-02 Authenticated service-to-service flows | high | FAIL | user->web: auth=none |
| CAC-NET-02 Data stores not exposed to the internet | critical | PASS | 1 element(s) checked |
| CAC-REC-01 Backups for data stores | medium | OPEN | orders_db: attribute 'backup' not stated |
```

## Extending
**New control**: add an object to a JSON file (same structure as `data/controls.json`) and pass it with `--controls` (example in the Italian section). **New notification channel (adapter)**: subclass `Notifier` (`integrations.py`) implementing `send(title, body, payload=None)`, then add it to the `--notify` choices in `cli.py`.

## Safety, dry-run, idempotency, audit
* The tool is **read-only**: it changes nothing and opens no connection unless explicitly requested (LLM / webhook); `serve` binds to `127.0.0.1` by default and supports constant-time `X-API-Key` validation (`CAC_API_KEY`).
* **Idempotent**: same input + same controls = same report (deterministic engine; AI can be disabled with `--no-ai`).
* The AI only receives findings and never decides outcomes or severities; an AI failure never blocks the deterministic result.
* No secrets in code: keys come from environment variables only.
* Traceability: every finding carries evidence, severity and framework references; `--fail-on` makes the outcome enforceable in a pipeline.

## Repo layout
See the tree in the Italian section. Tests: `/usr/bin/python3 -I -m unittest -v`.

## Public sources
OWASP ASVS, NIST CSF 2.0, NIST SP 800-53 r5, CIS Controls v8 (URLs above). Controls are an original synthesis; mappings are indicative, not an official crosswalk.

## Contacts
For further information, please reach out via email.

## License
MIT (see `LICENSE`). Personal portfolio project written from scratch from public documentation.
