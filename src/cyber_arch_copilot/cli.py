import argparse
import sys
from pathlib import Path

from . import engine, report as rep, prompts
from .integrations import StdoutNotifier, WebhookNotifier
from .llm import LLMClient
from .model import ParseError, parse_architecture, to_mermaid


def build_parser():
    p = argparse.ArgumentParser(prog="cyber-arch-copilot", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("review", help="review an architecture description")
    r.add_argument("file")
    r.add_argument("--controls", help="custom controls JSON")
    r.add_argument("--framework", help="only controls mapped to e.g. owasp_asvs, nist_800_53")
    r.add_argument("--format", choices=["md", "json"], default="md")
    r.add_argument("--output")
    r.add_argument("--no-ai", action="store_true", help="never call the LLM")
    r.add_argument("--fail-on", choices=["low", "medium", "high", "critical"])
    r.add_argument("--notify", choices=["stdout", "webhook"])
    d = sub.add_parser("diagram", help="emit a Mermaid diagram")
    d.add_argument("file")
    sv = sub.add_parser("serve", help="HTTP service exposing POST /review (for agent actions)")
    sv.add_argument("--host", default="127.0.0.1")
    sv.add_argument("--port", type=int, default=8080)
    sub.add_parser("list-controls", help="list the bundled controls")
    return p


def main(argv=None):
    a = build_parser().parse_args(argv)
    if a.cmd == "list-controls":
        for c in engine.load_controls():
            print("%-14s %-8s %s" % (c["id"], c["severity"], c["title"]))
        return 0
    if a.cmd == "serve":
        from .server import serve
        serve(a.host, a.port)
        return 0
    try:
        arch = parse_architecture(Path(a.file).read_text())
    except (ParseError, OSError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    if a.cmd == "diagram":
        sys.stdout.write(to_mermaid(arch))
        return 0
    report = engine.review(arch, engine.load_controls(a.controls), a.framework)
    summary = None
    client = LLMClient(enabled=not a.no_ai)
    if client.enabled:
        try:
            summary = client.chat(prompts.SYSTEM, prompts.render_summary(report))
        except Exception as e:  # AI is best-effort; never block the deterministic result
            print("warning: AI summary skipped (%s)" % type(e).__name__, file=sys.stderr)
    text = rep.to_json(report) if a.format == "json" else rep.to_markdown(report, summary)
    if a.output:
        Path(a.output).write_text(text)
    else:
        sys.stdout.write(text)
    if a.notify:
        n = WebhookNotifier() if a.notify == "webhook" else StdoutNotifier()
        n.send("Review: " + report["system"], rep.to_markdown(report), report["summary"])
    if a.fail_on and engine.worst_failure(report) >= engine.SEVERITY_ORDER[a.fail_on]:
        return 1
    return 0
