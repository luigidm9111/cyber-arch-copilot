# Synthetic Conversation Examples

All examples below use **100% synthetic data** (`Demo Shop`, `examples/sample_architecture.txt`).
The engine output in Mode B comes directly from executing `POST /review` on the local Python server.

---

## Example 1 — Mode A: Guided Intake (Triage)

> **User:** Hi, I need a security architecture review for a new project.
>
> **Agent:** Hello! I can help set up your security architecture review. What is the **project name**, and do you already have a **request or demand ID**?
>
> **User:** Project is *Demo Shop*, ID `REQ-2026-0042`.
>
> **Agent:** Thanks. Could you share a brief description of *Demo Shop* (purpose, scope, and main components)?
>
> **User:** Customer-facing web store backed by an internal API, an orders database, and an external payment gateway.
>
> **Agent:** Got it. Who is the **internal business sponsor** for this initiative?
> *(...collects remaining mandatory areas one question at a time: division, target date, business-blocking status, SaaS, SSO, custom dev...)*
>
> **Agent:** I have prepared and sent the intake templates (**Flows Table**, **SSDLC Checklist**) via email. Once completed, please upload the Flows Table here so I can validate it and prepare the pre-review brief for an architect.

---

## Example 2 — Mode B: Quick Review (Backed by `POST /review`)

> **User:** `quick review` for *Demo Shop* — here is the architecture description:
> ```text
> system: Demo Shop
> component web [webapp] internet_facing=true waf=false
> component api [service] internet_facing=false
> component orders_db [datastore] encryption_at_rest=true internet_facing=false backup=unknown
> component pay_gateway [external]
> flow user -> web protocol=https auth=none
> flow web -> api protocol=http auth=oauth2
> flow api -> orders_db protocol=tls auth=mtls
> flow api -> pay_gateway protocol=https auth=apikey
> setting mfa=true
> setting central_logging=true
> setting secrets_manager=false
> setting rbac=true
> ```
>
> **Agent:** *(calls `POST /review` → `200 OK`, `fail=4, pass=5, unknown=4`, plus KB search)*
>
> **Pre-Review Report — Demo Shop** *(Preliminary — requires human architect validation)*
>
> **Summary:** `fail=4`, `pass=5`, `unknown=4`
>
> **Failed Deterministic Controls (`POST /review`):**
> - `[HIGH]` **CAC-AUTH-02** Authenticated service-to-service flows — `user->web: auth=none` *(OWASP ASVS V13, NIST 800-53 IA-3/AC-3, CIS v8 6.1)*
> - `[HIGH]` **CAC-CRYPTO-01** Encryption in transit — `web->api: protocol=http` *(OWASP ASVS V9, NIST 800-53 SC-8, CIS v8 3.10)*
> - `[HIGH]` **CAC-SEC-01** Secrets in a managed vault — `settings: secrets_manager=False` *(OWASP ASVS V2.10/V6.4, NIST 800-53 IA-5, CIS v8 3)*
> - `[MEDIUM]` **CAC-NET-01** WAF in front of internet-facing components — `web: waf=False` *(OWASP ASVS V14, NIST 800-53 SC-7, CIS v8 12)*
>
> **Passed Controls (5):** `CAC-NET-02` (critical), `CAC-AUTH-01`, `CAC-CRYPTO-02`, `CAC-ACC-01`, `CAC-LOG-01`.
>
> **Open Questions (`open_questions` from engine):**
> - `[CAC-MON-01]` Who receives alerts and how are they triaged?
> - `[CAC-REC-01]` What are the backup frequency, retention and last restore test?
> - `[CAC-SDLC-01]` Is SAST run on every merge request?
> - `[CAC-SDLC-02]` How are third-party component vulnerabilities tracked?
>
> **Similar Projects (KB):** No similar projects found in KB.
>
> **Preliminary Advisory Assessment:** `High` risk — **Requires clarification / remediation** before sign-off.

See the rendered engine conversation screenshot: [Esempio di conversazione (resa dal motore)](../img/06-conversation-example.png) *(mixed IT UI labels / EN rule titles & questions from `controls.json`)*.

---

## Example 3 — Mode C: Status Lookup (Read-Only)

> **User:** `status Demo Shop`
>
> **Agent:** *(checks Historical Reviews KB → not found; queries connected Tracking Sub-Agent read-only)*
> Current tracking status for **Demo Shop**: `Pending Architect Assignment` (no final architectural decision recorded yet).
