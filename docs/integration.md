# Integration (generic)

## HTTP API (for Copilot Studio & Workflow Orchestrators)

Start the stdlib-only HTTP server:

```bash
export PYTHONPATH=src
export CAC_API_KEY="change-me"
python3 -m cyber_arch_copilot serve --host 127.0.0.1 --port 8080
```

* `GET /health` -> `{"status": "ok"}`
* `POST /review` -> JSON body `{"architecture": "<dsl>", "framework": "owasp_asvs"?, "format": "md"|"json"?}` (with `X-API-Key` header when `CAC_API_KEY` is set).

See [docs/copilot-studio/README.md](copilot-studio/README.md) for the full conversational pattern (triage, quick review, read-only status lookup, knowledge sources, and OpenAPI connector snippet).

## Notification Adapter (`Notifier`)

`integrations.Notifier` is an abstract interface (`send(title, body, payload)`).
Shipped: `StdoutNotifier` and `WebhookNotifier` (JSON POST to `WEBHOOK_URL`).

To deliver to a chat or ticketing system, subclass `Notifier` and map `payload`
to that system's documented API. Typical mapping (not implemented here):
* chat webhook: `title` -> card title, `body` -> text;
* issue tracker: one issue per `fail` finding, `control_id` as label.

Usage in CI: `cyber-arch-copilot review arch.txt --no-ai --fail-on high --notify webhook`.
