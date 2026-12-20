# Copilot Studio Conversational Pattern & HTTP API Integration

This guide documents a generic conversational architecture pattern (designed for **Microsoft Copilot Studio** or an equivalent enterprise chat orchestrator) that wraps `cyber-arch-copilot` as a deterministic security pre-review backend. *Note: no Power Platform `.zip` export or importable Copilot Studio YAML is included, and the Custom Connector has **not** been tested live in a Copilot Studio tenant.*

## 1. Objective

Security architecture reviews often bottleneck at initial intake: requestors send incomplete emails, templates are distributed manually, and architects spend time checking basic hygiene before doing real design review.

The conversational agent solves the repeatable front-end workflow while **keeping human accountability intact**:
- Guides requestors through structured intake (**Mode A — Triage**).
- Validates flow descriptions and runs deterministic public-framework checks (**Mode B — Quick Review**) by calling `cyber-arch-copilot serve` (`POST /review`).
- Looks up recorded review outcomes or current tracking status (**Mode C — Status Lookup**, read-only).
- Never approves, rejects, or invents technical findings autonomously; a human security architect owns final validation and sign-off.

## 2. Conversational Flow

```mermaid
flowchart TD
    U[User in Chat Channel] --> R{Intent / Mode}

    R -->|New request / Triage| A1[Collect mandatory intake areas<br/>one question at a time]
    A1 --> A2{Duplicate project<br/>in KB?}
    A2 -->|Yes| A3[Ask: new review or update]
    A2 -->|No| A4[Call PrepareTemplates action<br/>send flows + conditional forms]
    A3 --> A4
    A4 --> A5[User uploads completed<br/>architecture / flows table]
    A5 --> B1

    R -->|quick review / upload flows| B1[Validate fields:<br/>BLANK / TBD / INSUFFICIENT / WARNING]
    B1 -->|Critical gaps| B2[List exact corrections<br/>and stop]
    B1 -->|Complete| B3[Query KB:<br/>Reviews, Guidelines, Observations]
    B3 --> B4[POST /review<br/>cyber-arch-copilot HTTP API]
    B4 --> B5[Render Pre-Review Report:<br/>findings, KB refs, open questions]
    B5 -->|From Triage| B6[Call NotifyArchitect action<br/>interactive ownership card]

    R -->|status project| C1[Search Historical Reviews KB]
    C1 -->|Final outcome found| C2[Return date, outcome, notes]
    C1 -->|Pending or missing| C3[Query connected Tracking Sub-Agent<br/>read-only]
```

### Supported Modes
1. **Mode A — Guided Intake & Triage**:
   - Collects project name, optional request/demand ID, purpose/scope, internal sponsor, organisational unit, target feedback date, business-blocking impact, new SaaS usage, SSO plan, and custom software development flag (recording `"Don't know"` as `TBD`).
   - Triggers template preparation and email delivery (always an architecture/flows table, plus conditional SSO, SaaS, and SSDLC questionnaires).
   - Note on process boundary: automatic mailbox attachment ingestion is not assumed; the requestor uploads the completed table back into the chat to trigger validation and pre-review.
2. **Mode B — Quick Review (Pre-Review)**:
   - Activated by explicit commands (`quick review`, `review <project>`, `analyse flows`), by uploading an architecture/flows table, or automatically at the end of Mode A.
   - Classifies incomplete cells before running rules: `BLANK` (empty/placeholder), `TBD`, `INSUFFICIENT` (too vague), and `WARNING` (potentially inconsistent technical value). Halts on critical `BLANK`/`TBD`/`INSUFFICIENT` values.
   - Calls `POST /review` on the `cyber-arch-copilot` HTTP server to evaluate deterministic controls mapped to **OWASP ASVS**, **NIST CSF 2.0**, **NIST SP 800-53 r5**, and **CIS Controls v8**.
   - Produces a structured Pre-Review Report: flows analysed, deterministic findings, KB recommendations, similar historical projects (strictly from KB, never invented), open questions for the architect, and an advisory preliminary assessment (`Proceed`, `Proceed with observations`, `Requires clarification`, or `Reject`).
3. **Mode C — Status Lookup (Read-Only)**:
   - Triggered by `status <project>`.
   - Checks the Historical Reviews knowledge source first; if an outcome is final (`Approved`, `Approved with observations`, `Rejected`), returns it. Otherwise delegates read-only to a connected backlog/PMO sub-agent without inferring outcomes or promising dates.

## 3. Knowledge Sources

The agent queries three read-only knowledge datasets (e.g., SharePoint lists, structured Excel tables, or indexed documents):

| Dataset | Purpose | Typical Columns |
|---|---|---|
| **Historical Reviews** | Compare technologies and look up recorded outcomes | Project name, date, outcome, tech tags, protocol/auth summary |
| **Security Guidelines** | Ground recommendations in reusable domain guidance | Domain (API, IAM, Crypto, Secrets, Network, SSDLC/TPRM, Privacy), guideline title, text |
| **Historical Observations** | Surface recurring review remarks by category | Category, observation text, severity, trigger condition |

## 4. Generic Actions & Connectors

| Action / Connector | Type | Responsibility |
|---|---|---|
| `PrepareTemplates` | Workflow (e.g. Power Automate) | Copies selected templates to a draft folder and sends them to the requestor via email with the triage summary. |
| `NotifyArchitect` | Workflow + Adaptive Card | Sends the pre-review brief, findings, recommendations, and similar projects to the architect pool; records ownership when claimed and updates tracking. |
| `SearchHistoricalReviews` | Knowledge / Read Connector | Searches past reviews by technology tags or project name. |
| `SearchGuidelines` | Knowledge / Read Connector | Loads cross-domain security guidelines. |
| `SearchObservations` | Knowledge / Read Connector | Filters historical observations by category. |
| `TrackingSubAgent` | Connected Agent (optional) | Read-only status lookup when no final outcome is recorded in the KB. |
| `CyberArchReviewAPI` | HTTP Custom Connector | Calls `cyber-arch-copilot serve` (`POST /review`) for deterministic rule evaluation. |

## 5. Connecting to the Python Engine via HTTP API

Start the stdlib HTTP service locally or behind an internal TLS reverse proxy:

```bash
export PYTHONPATH=src
export CAC_API_KEY="replace-with-random-shared-secret"
python3 -m cyber_arch_copilot serve --host 127.0.0.1 --port 8080
```

### Endpoints

- `GET /health` → `200 OK` `{"status": "ok"}`
- `POST /review` (header `X-API-Key: <CAC_API_KEY>` when configured; max body 256 KiB):

**Request JSON**
```json
{
  "architecture": "system: Demo Shop
component web [webapp] internet_facing=true waf=false
flow user -> web protocol=https auth=none
setting mfa=true",
  "framework": "owasp_asvs",
  "format": "md"
}
```
- `architecture` (required): architecture-as-text DSL translated from chat intake or an uploaded flows table.
- `framework` (optional): filter controls (`owasp_asvs`, `nist_csf`, `nist_800_53`, `cis_v8`).
- `format` (optional): pass `"md"` to include a rendered `"markdown"` field alongside the structured `"report"` JSON.

**Response JSON (`200 OK`)**
- `report.system`: system name
- `report.summary`: counts (`pass`, `fail`, `unknown`, `not_applicable`)
- `report.findings`: sorted list of deterministic findings (`control_id`, `title`, `severity`, `status`, `evidence`, `recommendation`, `question`, `refs`)
- `report.open_questions`: list of questions generated for `unknown` / unstated attributes
- `markdown` (when `format="md"`): formatted Markdown report ready to embed in an architect brief or Adaptive Card

**Error responses**: `400` (missing/invalid JSON or unknown framework), `401` (missing/invalid `X-API-Key`), `413` (body > 256 KiB), `422` (DSL parse error).

### Minimal OpenAPI 3.0 Snippet (for Copilot Studio Custom Connector)

```yaml
openapi: 3.0.1
info:
  title: Cyber Arch Copilot Review API
  version: "1.0.0"
paths:
  /review:
    post:
      operationId: RunArchitectureReview
      parameters:
        - in: header
          name: X-API-Key
          required: true
          schema:
            type: string
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [architecture]
              properties:
                architecture: { type: string }
                framework: { type: string }
                format: { type: string, enum: [json, md] }
      responses:
        "200":
          description: Deterministic pre-review report
```

## Further Reading
- [Topics and System Instructions](topics-and-instructions.md)
- [Synthetic Conversation Examples](conversations.md)

## Anonymized UI Screenshots
- [Mode A — Guided Triage Chat](../img/01-copilot-chat-triage.png)
- [Mode B — Quick Review Chat (real `POST /review` output)](../img/02-copilot-chat-review.png)
- [Copilot Studio Configuration Overview](../img/03-copilot-studio-config.png)
- [Power Automate Flows & Adaptive Card Preview](../img/04-power-automate-flow.png)
