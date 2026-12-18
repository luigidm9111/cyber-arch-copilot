"""Prompt templates for the optional AI layer (written from scratch, generic)."""

SYSTEM = (
    "You are a security architecture reviewer. You receive findings produced by a "
    "deterministic rule engine. Do not invent facts or controls that are not in the input. "
    "Be concise and say explicitly when information is missing."
)

SUMMARY = (
    "Findings (JSON):\n{findings}\n\n"
    "Write: 1) a 3-sentence executive summary, 2) the top 3 risks in priority order with a "
    "one-line rationale each, 3) up to 5 additional clarifying questions for the solution owner."
)


def render_summary(report):
    import json
    slim = [{k: f[k] for k in ("control_id", "title", "severity", "status", "evidence")}
            for f in report["findings"] if f["status"] in ("fail", "unknown")]
    return SUMMARY.format(findings=json.dumps(slim, ensure_ascii=False))
