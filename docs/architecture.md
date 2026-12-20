# Architecture

```mermaid
flowchart LR
    U[User / Chat Channel<br/>Copilot Studio pattern] -->|POST /review| API[HTTP API<br/>server.py]
    IN[Architecture description<br/>text DSL / CLI] --> P[parser<br/>model.py]
    API --> P
    CT[(controls.json<br/>public-framework checklist)] --> E[rule engine<br/>engine.py]
    P --> E
    E --> R[report.py<br/>Markdown / JSON]
    E -. findings only .-> AI[optional LLM<br/>prompts.py + llm.py]
    AI -.-> R
    R --> API
    R --> N[Notifier interface<br/>stdout / generic webhook]
    P --> D[Mermaid diagram]
```

The engine is deterministic. The HTTP service (`serve`) exposes the exact same engine over `POST /review` and `GET /health` so conversational orchestrators (such as Copilot Studio via a Custom Connector or workflow action) can trigger reproducible pre-reviews. The optional AI layer only receives the failed/unknown findings, never the whole description, and its output is labelled as unverified.
