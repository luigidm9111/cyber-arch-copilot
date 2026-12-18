# cyber-arch-copilot

![python](https://img.shields.io/badge/python-3.9%2B-blue) ![deps](https://img.shields.io/badge/dependencies-stdlib%20only-green) ![tests](https://img.shields.io/badge/tests-17%20passing-brightgreen) ![license](https://img.shields.io/badge/license-MIT-lightgrey)

**Lingua / Language:** [Italiano](#italiano) · [English](#english)

---

# Italiano

## Indice
1. [Problema risolto](#problema-risolto) · 2. [A chi serve](#a-chi-serve) · 3. [Architettura](#architettura) · 4. [Installazione](#installazione) · 5. [Uso](#uso) · 6. [Formato input](#formato-input) · 7. [Output di esempio](#output-di-esempio) · 8. [Estendere](#estendere) · 9. [Sicurezza, dry-run, idempotenza, audit](#sicurezza-dry-run-idempotenza-audit) · 10. [Cosa dimostra](#cosa-dimostra) · 11. [Struttura repo](#struttura-repo) · 12. [Fonti pubbliche](#fonti-pubbliche) · 13. [Licenza](#licenza)

## Problema risolto
Le revisioni di sicurezza architetturali partono quasi sempre da una descrizione libera del sistema e da una checklist applicata a mano: lenta, poco ripetibile, con attributi dimenticati. `cyber-arch-copilot` trasforma una descrizione "architecture-as-text" in un modello, applica un insieme di controlli deterministici mappati (in modo indicativo) su OWASP ASVS, NIST CSF 2.0, NIST SP 800-53 r5 e CIS Controls v8, e produce un report con esiti **pass / fail / open**, raccomandazioni e **domande aperte** per tutto cio' che la descrizione non dichiara. Un layer AI opzionale riassume i risultati, ma non decide mai.

## A chi serve
Security architect, team di piattaforma e DevSecOps che vogliono una prima revisione ripetibile (anche in CI, con exit code) prima della revisione umana.

## Architettura
```mermaid
flowchart LR
    IN[descrizione architettura] --> P[parser DSL] --> M[modello]
    M --> D[diagramma Mermaid]
    M --> E[rule engine deterministico]
    CT[(controls.json)] --> E
    E --> R[report Markdown / JSON]
    E -. solo findings .-> AI[LLM opzionale, API OpenAI-compatibile] -.-> R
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

## Uso
```bash
python3 -m cyber_arch_copilot list-controls
python3 -m cyber_arch_copilot review  examples/sample_architecture.txt --no-ai
python3 -m cyber_arch_copilot review  examples/sample_architecture.txt --format json --fail-on high --no-ai
python3 -m cyber_arch_copilot review  examples/sample_architecture.txt --framework nist_800_53 --output report.md --no-ai
python3 -m cyber_arch_copilot diagram examples/sample_architecture.txt
```
Opzioni di `review`: `--controls` (file JSON di controlli personalizzati), `--framework`, `--format md|json`, `--output`, `--no-ai`, `--fail-on low|medium|high|critical` (exit 1 se c'e' un fail di severita' >= soglia), `--notify stdout|webhook` (`WEBHOOK_URL`). Layer AI: `LLM_API_BASE`, `LLM_API_KEY`, `LLM_MODEL`.

### Screenshot (output reale dei comandi)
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
Il report completo e' negli screenshot sopra.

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
* Il tool e' **di sola lettura**: non modifica nulla e non apre connessioni se non richieste esplicitamente (LLM / webhook).
* **Idempotente**: stesso input e stessi controlli = stesso report (motore deterministico; AI escludibile con `--no-ai`).
* L'AI riceve solo i findings e non decide esiti ne' severita'; un errore dell'AI non blocca il risultato deterministico.
* Nessun segreto nel codice: chiavi solo da variabili d'ambiente.
* Tracciabilita': ogni finding riporta evidenza, severita' e riferimenti ai framework; `--fail-on` rende l'esito verificabile in pipeline.

## Cosa dimostra
Threat/control modelling, mapping verso framework pubblici, separazione tra logica deterministica e AI (solo riassunto), design a interfacce (`Notifier`), test senza rete (urllib mockato).

## Struttura repo
```text
src/cyber_arch_copilot/  cli.py  model.py (parser+mermaid)  engine.py  report.py
                         integrations.py  llm.py  prompts.py  data/controls.json
examples/sample_architecture.txt
docs/  architecture.md  integration.md  img/*.png
tests/test_all.py
```
Test: `/usr/bin/python3 -I -m unittest -v`

## Fonti pubbliche
* OWASP ASVS: https://owasp.org/www-project-application-security-verification-standard/
* NIST CSF 2.0: https://www.nist.gov/cyberframework
* NIST SP 800-53 Rev. 5: https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
* CIS Controls v8: https://www.cisecurity.org/controls/v8

I controlli sono una sintesi originale; le mappature sono indicative e non costituiscono un crosswalk ufficiale.

## Licenza
MIT (vedi `LICENSE`). Progetto personale di portfolio scritto da zero da documentazione pubblica.

---

# English

## Table of contents
1. [Problem solved](#problem-solved) · 2. [Who is it for](#who-is-it-for) · 3. [Architecture](#architecture-1) · 4. [Installation](#installation) · 5. [Usage](#usage) · 6. [Input format](#input-format) · 7. [Sample output](#sample-output) · 8. [Extending](#extending) · 9. [Safety, dry-run, idempotency, audit](#safety-dry-run-idempotency-audit) · 10. [What it demonstrates](#what-it-demonstrates) · 11. [Repo layout](#repo-layout) · 12. [Public sources](#public-sources) · 13. [License](#license)

## Problem solved
Architecture security reviews usually start from a free-form description and a checklist applied by hand: slow, hard to repeat, with forgotten attributes. `cyber-arch-copilot` turns an "architecture-as-text" description into a model, applies deterministic controls mapped (indicatively) to OWASP ASVS, NIST CSF 2.0, NIST SP 800-53 r5 and CIS Controls v8, and produces a report with **pass / fail / open** outcomes, recommendations and **open questions** for everything the description leaves unstated. An optional AI layer summarises results; it never decides.

## Who is it for
Security architects, platform teams and DevSecOps engineers who want a repeatable first-pass review (also in CI, via exit codes) ahead of human review.

## Architecture
```mermaid
flowchart LR
    IN[architecture description] --> P[DSL parser] --> M[model]
    M --> D[Mermaid diagram]
    M --> E[deterministic rule engine]
    CT[(controls.json)] --> E
    E --> R[Markdown / JSON report]
    E -. findings only .-> AI[optional LLM, OpenAI-compatible API] -.-> R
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

## Usage
```bash
python3 -m cyber_arch_copilot list-controls
python3 -m cyber_arch_copilot review  examples/sample_architecture.txt --no-ai
python3 -m cyber_arch_copilot review  examples/sample_architecture.txt --format json --fail-on high --no-ai
python3 -m cyber_arch_copilot review  examples/sample_architecture.txt --framework nist_800_53 --output report.md --no-ai
python3 -m cyber_arch_copilot diagram examples/sample_architecture.txt
```
`review` options: `--controls` (custom controls JSON), `--framework`, `--format md|json`, `--output`, `--no-ai`, `--fail-on low|medium|high|critical` (exit 1 on a failure at or above the threshold), `--notify stdout|webhook` (`WEBHOOK_URL`). AI layer: `LLM_API_BASE`, `LLM_API_KEY`, `LLM_MODEL`.

Screenshots of the real command output (same images as in the Italian section): `docs/img/01-list-controls.png`, `02-review.png`, `03-diagram-json.png`, `04-report-rendered.png`, `05-tests.png`.

![report](docs/img/04-report-rendered.png)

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
* The tool is **read-only**: it changes nothing and opens no connection unless explicitly requested (LLM / webhook).
* **Idempotent**: same input + same controls = same report (deterministic engine; AI can be disabled with `--no-ai`).
* The AI only receives findings and never decides outcomes or severities; an AI failure never blocks the deterministic result.
* No secrets in code: keys come from environment variables only.
* Traceability: every finding carries evidence, severity and framework references; `--fail-on` makes the outcome enforceable in a pipeline.

## What it demonstrates
Threat/control modelling, mapping to public frameworks, separation of deterministic logic from AI (summary only), interface-based design (`Notifier`), network-free tests (mocked urllib).

## Repo layout
See the tree in the Italian section. Tests: `/usr/bin/python3 -I -m unittest -v`.

## Public sources
OWASP ASVS, NIST CSF 2.0, NIST SP 800-53 r5, CIS Controls v8 (URLs above). Controls are an original synthesis; mappings are indicative, not an official crosswalk.

## License
MIT (see `LICENSE`). Personal portfolio project written from scratch from public documentation.
