"""Tiny architecture-as-text DSL and its parser.

Grammar (one statement per line, '#' starts a comment):
    system: <name>
    component <name> [<type>] key=value ...
    flow <src> -> <dst> key=value ...
    setting key=value ...
Values "true"/"false" become booleans, everything else stays a string.
"""
import re
from dataclasses import dataclass, field


class ParseError(ValueError):
    pass


@dataclass
class Component:
    name: str
    type: str = "generic"
    attrs: dict = field(default_factory=dict)


@dataclass
class Flow:
    src: str
    dst: str
    attrs: dict = field(default_factory=dict)


@dataclass
class Architecture:
    name: str = "unnamed"
    components: dict = field(default_factory=dict)
    flows: list = field(default_factory=list)
    settings: dict = field(default_factory=dict)


_KV = re.compile(r"([A-Za-z_][\w.-]*)=(\S*)")


def _coerce(v):
    low = v.lower()
    if low in ("true", "yes"):
        return True
    if low in ("false", "no"):
        return False
    return v


def _kv(text):
    return {k: _coerce(v) for k, v in _KV.findall(text)}


def parse_architecture(text):
    arch = Architecture()
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if line.lower().startswith("system:"):
            arch.name = line.split(":", 1)[1].strip() or "unnamed"
        elif line.startswith("component "):
            m = re.match(r"component\s+(\S+)(?:\s+\[(\w+)\])?(.*)$", line)
            if not m:
                raise ParseError("line %d: bad component" % n)
            arch.components[m.group(1)] = Component(m.group(1), m.group(2) or "generic", _kv(m.group(3)))
        elif line.startswith("flow "):
            m = re.match(r"flow\s+(\S+)\s*->\s*(\S+)(.*)$", line)
            if not m:
                raise ParseError("line %d: bad flow" % n)
            arch.flows.append(Flow(m.group(1), m.group(2), _kv(m.group(3))))
        elif line.startswith("setting "):
            arch.settings.update(_kv(line[len("setting "):]))
        else:
            raise ParseError("line %d: unrecognised statement: %r" % (n, line))
    for f in arch.flows:  # endpoints that are not declared are external actors
        for e in (f.src, f.dst):
            arch.components.setdefault(e, Component(e, "external"))
    return arch


def to_mermaid(arch):
    """Render the parsed architecture as a Mermaid flowchart."""
    out = ["flowchart LR"]
    shapes = {"datastore": ("[(", ")]"), "external": ("([", "])")}
    for c in arch.components.values():
        o, cl = shapes.get(c.type, ("[", "]"))
        out.append('    %s%s"%s (%s)"%s' % (_id(c.name), o, c.name, c.type, cl))
    for f in arch.flows:
        label = f.attrs.get("protocol", "?")
        out.append("    %s -->|%s| %s" % (_id(f.src), label, _id(f.dst)))
    return "\n".join(out) + "\n"


def _id(name):
    return re.sub(r"\W", "_", name)
