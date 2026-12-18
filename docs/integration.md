# Integration (generic)

`integrations.Notifier` is an abstract interface (`send(title, body, payload)`).
Shipped: `StdoutNotifier` and `WebhookNotifier` (JSON POST to `WEBHOOK_URL`).

To deliver to a chat or ticketing system, subclass `Notifier` and map `payload`
to that system's documented API. Typical mapping (not implemented here):
* chat webhook: `title` -> card title, `body` -> text;
* issue tracker: one issue per `fail` finding, `control_id` as label.

Usage in CI: `cyber-arch-copilot review arch.txt --no-ai --fail-on high --notify webhook`.
