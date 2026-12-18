# Architecture

```mermaid
flowchart LR
    IN[Architecture description<br/>text DSL] --> P[parser<br/>model.py]
    CT[(controls.json<br/>public-framework checklist)] --> E[rule engine<br/>engine.py]
    P --> E
    E --> R[report.py<br/>Markdown / JSON]
    E -. findings only .-> AI[optional LLM<br/>prompts.py + llm.py]
    AI -.-> R
    R --> N[Notifier interface<br/>stdout / generic webhook]
    P --> D[Mermaid diagram]
```

The engine is deterministic. The AI layer only receives the failed/unknown findings,
never the whole description, and its output is labelled as unverified.
