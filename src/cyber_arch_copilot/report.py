"""Markdown / JSON rendering."""
import json

ICON = {"fail": "FAIL", "pass": "PASS", "unknown": "OPEN", "not_applicable": "N/A"}


def to_json(report):
    return json.dumps(report, indent=2, ensure_ascii=False)


def to_markdown(report, ai_summary=None):
    L = ["# Security review: %s" % report["system"], ""]
    L.append("Summary: " + ", ".join("%s=%d" % kv for kv in sorted(report["summary"].items())))
    L.append("")
    if ai_summary:
        L += ["## AI-assisted summary (unverified, review before use)", "", ai_summary, ""]
    L += ["## Findings", "", "| Control | Severity | Status | Evidence |", "|---|---|---|---|"]
    for f in report["findings"]:
        L.append("| %s %s | %s | %s | %s |" % (f["control_id"], f["title"], f["severity"],
                 ICON[f["status"]], "; ".join(f["evidence"]).replace("|", "/")))
    fails = [f for f in report["findings"] if f["status"] == "fail"]
    if fails:
        L += ["", "## Recommendations", ""]
        for f in fails:
            refs = ", ".join("%s: %s" % (k, "/".join(v)) for k, v in f["refs"].items())
            L.append("- **%s** - %s _(refs: %s)_" % (f["control_id"], f["recommendation"], refs))
    if report["open_questions"]:
        L += ["", "## Open questions", ""]
        for q in report["open_questions"]:
            L.append("- [%s] %s" % (q["control_id"], q["question"]))
    return "\n".join(L) + "\n"
