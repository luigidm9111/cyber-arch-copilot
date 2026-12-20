# Technical Appendix — CLI, HTTP API & Tests

This appendix collects the command-line usage and terminal output captures for the deterministic Python backend (`cyber-arch-copilot`). For the primary conversational workflow (**Microsoft Copilot Studio + Power Automate**), see the [main README](../README.md) and [`docs/copilot-studio/`](copilot-studio/README.md).

## Installation (stdlib only, Python >= 3.9)

```bash
export PYTHONPATH=src
python3 -m cyber_arch_copilot list-controls
```

## CLI Commands

```bash
python3 -m cyber_arch_copilot list-controls
python3 -m cyber_arch_copilot review  examples/sample_architecture.txt --no-ai
python3 -m cyber_arch_copilot review  examples/sample_architecture.txt --format json --fail-on high --no-ai
python3 -m cyber_arch_copilot review  examples/sample_architecture.txt --framework nist_800_53 --output report.md --no-ai
python3 -m cyber_arch_copilot diagram examples/sample_architecture.txt
```

## Stdlib HTTP Server (for Copilot Studio Custom Connector / Power Automate)

```bash
export CAC_API_KEY="optional-shared-secret"
python3 -m cyber_arch_copilot serve --host 127.0.0.1 --port 8080
```

Example call:

```bash
curl -s -X POST http://127.0.0.1:8080/review \
  -H "Content-Type: application/json" -H "X-API-Key: $CAC_API_KEY" \
  -d '{"architecture":"system: Demo\ncomponent web [webapp] internet_facing=true waf=false\nflow user -> web protocol=https auth=none","format":"md"}'
```

## Terminal Screenshots (Real Command Output)

### `list-controls`
![list-controls](img/01-list-controls.png)

### `review` (exit 1 with `--fail-on high`)
![review](img/02-review.png)

### `diagram` (Mermaid JSON output)
![diagram](img/03-diagram-json.png)

### Rendered Markdown Report
![report](img/04-report-rendered.png)

### Unit Tests (`24 passing`)
![tests](img/05-tests.png)

### Legacy Engine Conversation Render
> *Language note (IT/EN):* Italian UI framing labels (`CONTROLLI FAIL`, `CONTROLLI PASS`, `DOMANDE APERTE`) are intentionally paired with English rule titles/questions emitted directly by `controls.json` / `engine.py`.

![engine conversation](img/06-conversation-example.png)
