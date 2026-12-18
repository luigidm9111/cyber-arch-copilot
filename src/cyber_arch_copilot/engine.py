"""Deterministic rule engine: evaluates controls against an Architecture."""
import json
from dataclasses import dataclass, field, asdict
from pathlib import Path

SEVERITY_ORDER = {"critical": 4, "high": 3, "medium": 2, "low": 1, "info": 0}
DEFAULT_CONTROLS = Path(__file__).parent / "data" / "controls.json"


@dataclass
class Finding:
    control_id: str
    title: str
    severity: str
    status: str  # pass | fail | unknown | not_applicable
    evidence: list = field(default_factory=list)
    recommendation: str = ""
    question: str = ""
    refs: dict = field(default_factory=dict)


def load_controls(path=None):
    data = json.loads(Path(path or DEFAULT_CONTROLS).read_text())
    return data["controls"]


def _items(arch, rule):
    scope = rule["scope"]
    where = rule.get("where", {})
    if scope == "setting":
        return [("settings", arch.settings)]
    if scope == "component":
        pool = [(c.name, dict(c.attrs, type=c.type, name=c.name)) for c in arch.components.values()]
    elif scope == "flow":
        pool = []
        for f in arch.flows:
            a = dict(f.attrs, src=f.src, dst=f.dst)
            a["src_type"] = arch.components[f.src].type
            a["dst_type"] = arch.components[f.dst].type
            pool.append(("%s->%s" % (f.src, f.dst), a))
    else:
        raise ValueError("unknown scope %r" % scope)
    return [(n, a) for n, a in pool if all(a.get(k) == v for k, v in where.items())]


def _check(op, value, expected):
    if op == "is_true":
        return value is True
    if op == "is_false":
        return value is False
    if op == "eq":
        return value == expected
    if op == "in":
        return str(value).lower() in [str(e).lower() for e in expected]
    if op == "not_in":
        return str(value).lower() not in [str(e).lower() for e in expected]
    raise ValueError("unknown op %r" % op)


def evaluate_control(arch, control):
    rule = control["rule"]
    items = _items(arch, rule)
    fails, unknowns = [], []
    for name, attrs in items:
        val = attrs.get(rule["attr"])
        if val is None or str(val).lower() == "unknown":
            unknowns.append("%s: attribute '%s' not stated" % (name, rule["attr"]))
        elif not _check(rule["op"], val, rule.get("value")):
            fails.append("%s: %s=%s" % (name, rule["attr"], val))
    if fails:
        status, ev = "fail", fails
    elif unknowns:
        status, ev = "unknown", unknowns
    elif not items:
        status, ev = "not_applicable", ["no matching element in the description"]
    else:
        status, ev = "pass", ["%d element(s) checked" % len(items)]
    return Finding(control["id"], control["title"], control["severity"], status, ev,
                   control.get("recommendation", ""), control.get("question", ""),
                   control.get("refs", {}))


def review(arch, controls, framework=None):
    """Return a report dict. `framework` filters controls by a refs key (e.g. 'owasp_asvs')."""
    selected = [c for c in controls if not framework or c.get("refs", {}).get(framework)]
    findings = [evaluate_control(arch, c) for c in selected]
    findings.sort(key=lambda f: (f.status != "fail", -SEVERITY_ORDER[f.severity], f.control_id))
    counts = {}
    for f in findings:
        counts[f.status] = counts.get(f.status, 0) + 1
    questions = [{"control_id": f.control_id, "question": f.question, "evidence": f.evidence}
                 for f in findings if f.status == "unknown" and f.question]
    return {"system": arch.name, "summary": counts,
            "findings": [asdict(f) for f in findings], "open_questions": questions}


def worst_failure(report):
    sev = [SEVERITY_ORDER[f["severity"]] for f in report["findings"] if f["status"] == "fail"]
    return max(sev) if sev else -1
