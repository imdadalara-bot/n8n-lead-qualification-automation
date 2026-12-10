"""Generates the to-be BPMN 2.0 XML (with diagram layout) and matching SVG renders
of the to-be and as-is processes from one layout spec, so the files never drift apart."""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent

INK, CITRON, MUTED, LINE = "#16161D", "#C7D62B", "#6B6B78", "#3A3A46"
RED = "#E5484D"
FONT = "Inter, DejaVu Sans, sans-serif"

# ---------------------------------------------------------------- to-be spec
POOL_X, POOL_Y = 40, 40
LANE_LABEL_W = 34
LANES = [("n8n automation", 290), ("Sales & marketing", 210)]

# id: (kind, label, x, y, w, h) — x/y top-left; events 36x36, gateways 50x50, tasks 130x70
TOBE = {
    "start":      ("startMessage", "Form\nsubmitted",       120, 152, 36, 36),
    "receive":    ("task", "Receive lead\n(webhook)",        200, 135, 130, 70),
    "validate":   ("task", "Validate &\nnormalize",          380, 135, 130, 70),
    "gwValid":    ("xor",  "Valid?",                         560, 145, 50, 50),
    "score":      ("task", "Score lead\n(0-100)",            660, 135, 130, 70),
    "reject":     ("task", "Reply 400\nwith errors",         660, 215, 130, 70),
    "endReject":  ("end",  "Lead\nrejected",                 840, 232, 36, 36),
    "gwTier":     ("xor",  "Tier?",                          960, 145, 50, 50),
    "hot":        ("task", "Alert sales\n(call < 1 h)",      1040, 390, 130, 70),
    "warm":       ("task", "Add to nurture\nsequence",       1210, 390, 130, 70),
    "cold":       ("task", "Archive in CRM\n(newsletter)",   1380, 390, 130, 70),
    "gwJoin":     ("xor",  "",                               1570, 145, 50, 50),
    "reply":      ("task", "Reply 200\nwith next action",    1670, 135, 130, 70),
    "endOk":      ("end",  "Lead\nqualified",                1850, 152, 36, 36),
}
# (source, target, label, waypoints or None, label position or None)
FLOWS = [
    ("start", "receive", "", None, None), ("receive", "validate", "", None, None),
    ("validate", "gwValid", "", None, None),
    ("gwValid", "score", "yes", None, (635, 160)),
    ("gwValid", "reject", "no", [(585, 195), (585, 250), (660, 250)], (595, 228)),
    ("reject", "endReject", "", None, None),
    ("score", "gwTier", "", None, None),
    ("gwTier", "hot", "hot", [(985, 195), (985, 360), (1105, 360), (1105, 390)], (1113, 375)),
    ("gwTier", "warm", "warm", [(985, 195), (985, 360), (1275, 360), (1275, 390)], (1283, 375)),
    ("gwTier", "cold", "cold", [(985, 195), (985, 360), (1445, 360), (1445, 390)], (1453, 375)),
    ("hot", "gwJoin", "", [(1105, 460), (1105, 495), (1595, 495), (1595, 195)], None),
    ("warm", "gwJoin", "", [(1275, 460), (1275, 495), (1595, 495), (1595, 195)], None),
    ("cold", "gwJoin", "", [(1445, 460), (1445, 495), (1595, 495), (1595, 195)], None),
    ("gwJoin", "reply", "", None, None), ("reply", "endOk", "", None, None),
]
POOL_W = 1900


def center(e):
    _, _, x, y, w, h = e
    return x + w / 2, y + h / 2


def anchor(e, side):
    _, _, x, y, w, h = e
    return {"r": (x + w, y + h / 2), "l": (x, y + h / 2), "t": (x + w / 2, y), "b": (x + w / 2, y + h)}[side]


def route(spec, a, b, wps=None):
    """Orthogonal waypoints between two elements."""
    if wps:
        return wps
    ea, eb = spec[a], spec[b]
    (ax, ay), (bx, by) = center(ea), center(eb)
    if abs(ay - by) < 1:
        return [anchor(ea, "r"), anchor(eb, "l")]
    if eb[0] == "xor" and by < ay:  # rising into a join gateway: up from source top, then right
        sx, sy = anchor(ea, "t")
        return [(sx, sy), (sx, by), anchor(eb, "l")] if sx < bx - 25 else [(sx, sy), (bx, by + 25)]
    if ea[0] == "xor":  # leave a gateway from top/bottom, then go horizontal or down
        sx, sy = anchor(ea, "t" if by < ay else "b")
        tx, ty = anchor(eb, "l")
        if eb[3] > ea[3] + ea[5] + 100:  # far below: drop down then enter from top
            tx, ty = anchor(eb, "t")
            return [(sx, sy), (sx, sy + 40), (tx, sy + 40), (tx, ty)] if abs(sx - tx) > 1 else [(sx, sy), (tx, ty)]
        return [(sx, sy), (sx, ty), (tx, ty)]
    return [anchor(ea, "r"), ((anchor(ea, "r")[0] + anchor(eb, "l")[0]) / 2, ay),
            ((anchor(ea, "r")[0] + anchor(eb, "l")[0]) / 2, by), anchor(eb, "l")]


# ------------------------------------------------------------ BPMN XML out
def bpmn_xml():
    lane_y = POOL_Y
    lane_of = {}
    for name, h in LANES:
        for k, e in TOBE.items():
            cy = center(e)[1]
            if lane_y <= cy < lane_y + h:
                lane_of.setdefault(name, []).append(k)
        lane_y += h
    tag = {"startMessage": "startEvent", "end": "endEvent", "task": "task", "xor": "exclusiveGateway"}
    proc = ['<bpmn:laneSet id="LaneSet_1">']
    for i, (name, _) in enumerate(LANES):
        refs = "".join(f"<bpmn:flowNodeRef>{k}</bpmn:flowNodeRef>" for k in lane_of.get(name, []))
        proc.append(f'<bpmn:lane id="Lane_{i}" name="{escape(name)}">{refs}</bpmn:lane>')
    proc.append("</bpmn:laneSet>")
    for k, (kind, label, *_r) in TOBE.items():
        ins = [f"<bpmn:incoming>f_{a}_{b}</bpmn:incoming>" for a, b, *_ in FLOWS if b == k]
        outs = [f"<bpmn:outgoing>f_{a}_{b}</bpmn:outgoing>" for a, b, *_ in FLOWS if a == k]
        body = "".join(ins + outs)
        if kind == "startMessage":
            body += '<bpmn:messageEventDefinition id="med_1"/>'
        proc.append(f'<bpmn:{tag[kind]} id="{k}" name="{escape(label.replace(chr(10), " "))}">{body}</bpmn:{tag[kind]}>')
    for a, b, lab, *_ in FLOWS:
        name = f' name="{lab}"' if lab else ""
        proc.append(f'<bpmn:sequenceFlow id="f_{a}_{b}" sourceRef="{a}" targetRef="{b}"{name}/>')

    total_h = sum(h for _, h in LANES)
    di = [f'<bpmndi:BPMNShape id="Pool_di" bpmnElement="Pool" isHorizontal="true">'
          f'<dc:Bounds x="{POOL_X}" y="{POOL_Y}" width="{POOL_W}" height="{total_h}"/></bpmndi:BPMNShape>']
    y = POOL_Y
    for i, (_, h) in enumerate(LANES):
        di.append(f'<bpmndi:BPMNShape id="Lane_{i}_di" bpmnElement="Lane_{i}" isHorizontal="true">'
                  f'<dc:Bounds x="{POOL_X + 30}" y="{y}" width="{POOL_W - 30}" height="{h}"/></bpmndi:BPMNShape>')
        y += h
    for k, (kind, _l, x, y0, w, h) in TOBE.items():
        extra = ' isMarkerVisible="true"' if kind == "xor" else ""
        di.append(f'<bpmndi:BPMNShape id="{k}_di" bpmnElement="{k}"{extra}><dc:Bounds x="{x}" y="{y0}" width="{w}" height="{h}"/></bpmndi:BPMNShape>')
    for a, b, _l, wps, _p in FLOWS:
        pts = "".join(f'<di:waypoint x="{round(px)}" y="{round(py)}"/>' for px, py in route(TOBE, a, b, wps))
        di.append(f'<bpmndi:BPMNEdge id="f_{a}_{b}_di" bpmnElement="f_{a}_{b}">{pts}</bpmndi:BPMNEdge>')

    return f'''<?xml version="1.0" encoding="UTF-8"?>
<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL"
  xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI"
  xmlns:dc="http://www.omg.org/spec/DD/20100524/DC"
  xmlns:di="http://www.omg.org/spec/DD/20100524/DI"
  id="Definitions_LeadIntake" targetNamespace="http://bpmn.io/schema/bpmn">
  <bpmn:collaboration id="Collaboration_1">
    <bpmn:participant id="Pool" name="Lead intake &amp; qualification (to-be)" processRef="Process_LeadIntake"/>
  </bpmn:collaboration>
  <bpmn:process id="Process_LeadIntake" isExecutable="false">
    {chr(10).join("    " + p for p in proc).strip()}
  </bpmn:process>
  <bpmndi:BPMNDiagram id="Diagram_1">
    <bpmndi:BPMNPlane id="Plane_1" bpmnElement="Collaboration_1">
    {chr(10).join("      " + d for d in di).strip()}
    </bpmndi:BPMNPlane>
  </bpmndi:BPMNDiagram>
</bpmn:definitions>
'''


# --------------------------------------------------------------- SVG out
def text_lines(cx, cy, label, size=13, weight=500, color=INK, lh=16):
    lines = label.split("\n")
    y0 = cy - (len(lines) - 1) * lh / 2
    return "".join(
        f'<text x="{cx}" y="{y0 + i * lh}" font-size="{size}" font-weight="{weight}" fill="{color}" '
        f'text-anchor="middle" dominant-baseline="central">{escape(s)}</text>' for i, s in enumerate(lines))


def shape_svg(kind, label, x, y, w, h, accent=False, pain=None):
    cx, cy = x + w / 2, y + h / 2
    out = []
    if kind == "task":
        fill = "#F6F9DA" if accent else "#FFFFFF"
        stroke = "#9AA81A" if accent else INK
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>')
        out.append(text_lines(cx, cy, label))
    elif kind in ("start", "startMessage"):
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{w/2}" fill="#fff" stroke="{INK}" stroke-width="1.6"/>')
        if kind == "startMessage":
            out.append(f'<rect x="{cx-9}" y="{cy-6}" width="18" height="12" fill="none" stroke="{INK}" stroke-width="1.3"/>'
                       f'<path d="M{cx-9},{cy-6} L{cx},{cy+1} L{cx+9},{cy-6}" fill="none" stroke="{INK}" stroke-width="1.3"/>')
        out.append(text_lines(cx, y + h + 22, label, size=12, weight=400, color=MUTED, lh=14))
    elif kind == "end":
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{w/2 - 1.5}" fill="#fff" stroke="{INK}" stroke-width="4"/>')
        out.append(text_lines(cx, y + h + 22, label, size=12, weight=400, color=MUTED, lh=14))
    elif kind == "xor":
        out.append(f'<polygon points="{cx},{y} {x+w},{cy} {cx},{y+h} {x},{cy}" fill="#fff" stroke="{INK}" stroke-width="1.6"/>')
        out.append(f'<path d="M{cx-8},{cy-8} L{cx+8},{cy+8} M{cx+8},{cy-8} L{cx-8},{cy+8}" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>')
        if label:
            out.append(text_lines(cx, y - 14, label, size=12, weight=600, color=INK))
    if pain:
        bx, by = x + w - 10, y - 10
        out.append(f'<circle cx="{bx}" cy="{by}" r="11" fill="{RED}"/>'
                   f'<text x="{bx}" y="{by}" font-size="13" font-weight="700" fill="#fff" text-anchor="middle" dominant-baseline="central">{pain}</text>')
    return "".join(out)


def flows_svg(spec, flows):
    out, drawn = [], set()
    for f in flows:
        a, b, lab = f[0], f[1], f[2]
        wps = f[3] if len(f) > 3 else None
        lpos = f[4] if len(f) > 4 else None
        pts = route(spec, a, b, wps)
        d = "M" + " L".join(f"{px},{py}" for px, py in pts)
        out.append(f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="1.5" stroke-linejoin="round" marker-end="url(#arr)"/>')
        if lab:
            if lpos is None:
                (x1, y1), (x2, y2) = pts[0], pts[1]
                lpos = ((x1 + x2) / 2 + (10 if x1 == x2 else 0), (y1 + y2) / 2 - (0 if x1 == x2 else 9))
            out.append(f'<text x="{lpos[0]}" y="{lpos[1]}" font-size="11.5" font-weight="600" fill="{MUTED}" dominant-baseline="central">{lab}</text>')
    return "".join(out)


def pool_svg(title, lanes, width):
    out, y = [], POOL_Y
    total = sum(h for _, h in lanes)
    out.append(f'<rect x="{POOL_X}" y="{POOL_Y}" width="{width}" height="{total}" fill="#FBFBF8" stroke="{INK}" stroke-width="1.6"/>')
    out.append(f'<rect x="{POOL_X}" y="{POOL_Y}" width="{LANE_LABEL_W}" height="{total}" fill="{INK}"/>')
    out.append(f'<text transform="translate({POOL_X + 22},{POOL_Y + total/2}) rotate(-90)" font-size="13" font-weight="700" fill="#fff" text-anchor="middle" letter-spacing="0.5">{escape(title)}</text>')
    for i, (name, h) in enumerate(lanes):
        if i:
            out.append(f'<line x1="{POOL_X + LANE_LABEL_W}" y1="{y}" x2="{POOL_X + width}" y2="{y}" stroke="{INK}" stroke-width="1"/>')
        out.append(f'<line x1="{POOL_X + LANE_LABEL_W + 30}" y1="{y}" x2="{POOL_X + LANE_LABEL_W + 30}" y2="{y + h}" stroke="#D5D5CF" stroke-width="1"/>')
        out.append(f'<text transform="translate({POOL_X + LANE_LABEL_W + 19},{y + h/2}) rotate(-90)" font-size="12" font-weight="600" fill="{MUTED}" text-anchor="middle">{escape(name)}</text>')
        y += h
    return "".join(out)


def svg_doc(w, h, heading, sub, body, legend=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">
<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{LINE}"/></marker></defs>
<rect width="{w}" height="{h}" fill="#FFFFFF"/>
<text x="40" y="44" font-size="22" font-weight="700" fill="{INK}">{escape(heading)}</text>
<text x="40" y="70" font-size="14" fill="{MUTED}">{escape(sub)}</text>
<g transform="translate(0,60)">{body}</g>
{legend}
</svg>'''


def tobe_svg():
    accent = {"receive", "validate", "score", "reply"}
    body = pool_svg("TO-BE  ·  AUTOMATED", LANES, POOL_W + 30)
    body += flows_svg(TOBE, FLOWS)
    for k, e in TOBE.items():
        body += shape_svg(*e, accent=k in accent)
    legend = (f'<rect x="40" y="{660}" width="16" height="12" rx="3" fill="#F6F9DA" stroke="#9AA81A"/>'
              f'<text x="64" y="{666}" font-size="12.5" fill="{MUTED}" dominant-baseline="central">Step run by the n8n workflow</text>'
              f'<text x="1960" y="{666}" font-size="12.5" fill="{MUTED}" text-anchor="end" dominant-baseline="central">BPMN 2.0 · source file: bpmn/lead-intake-to-be.bpmn</text>')
    return svg_doc(2000, 690, "To-be process: lead intake & qualification",
                   "Every lead is validated, scored and routed in seconds, and the prospect gets an answer right away.", body, legend)


# as-is (illustrative manual process the automation replaces)
ASIS_LANES = [("Assistant", 230), ("Sales rep", 200)]
ASIS = {
    "start":   ("startMessage", "Lead email\narrives",      120, 152, 36, 36),
    "copy":    ("task", "Copy details\ninto spreadsheet",     200, 135, 140, 70),
    "judge":   ("task", "Judge budget &\nfit by feel",        390, 135, 140, 70),
    "gw":      ("xor",  "Looks good?",                        580, 145, 50, 50),
    "inbox":   ("task", "Leave in inbox\nfor later",          740, 135, 140, 70),
    "endLost": ("end",  "Lead goes\ncold",                    930, 152, 36, 36),
    "fwd":     ("task", "Forward email\nto sales rep",        690, 320, 140, 70),
    "call":    ("task", "Call back\n(often next day)",        880, 320, 140, 70),
    "endOk":   ("end",  "Lead\ncontacted",                    1070, 337, 36, 36),
}
ASIS_FLOWS = [("start", "copy", ""), ("copy", "judge", ""), ("judge", "gw", ""),
              ("gw", "inbox", "no / unsure", None, (642, 158)),
              ("inbox", "endLost", ""), ("gw", "fwd", "yes", [(605, 195), (605, 355), (690, 355)], (615, 260)),
              ("fwd", "call", ""), ("call", "endOk", "")]
PAINS = {"copy": "1", "judge": "2", "inbox": "3", "call": "4"}
PAIN_TEXT = ["Manual copy-paste: slow and error-prone", "No shared scoring rules: two people, two answers",
             "Unsure leads sit in the inbox and are forgotten", "Hot leads wait hours before anyone calls"]


def asis_svg():
    W = 1650
    body = pool_svg("AS-IS  ·  MANUAL", ASIS_LANES, 1110)
    body += flows_svg(ASIS, ASIS_FLOWS)
    for k, e in ASIS.items():
        body += shape_svg(*e, pain=PAINS.get(k))
    px, py = 1220, 40
    body += f'<rect x="{px}" y="{py}" width="390" height="430" rx="14" fill="#FFF5F5" stroke="#F3C5C6"/>'
    body += f'<text x="{px+24}" y="{py+38}" font-size="15" font-weight="700" fill="{INK}">Where time and leads are lost</text>'
    for i, t in enumerate(PAIN_TEXT):
        yy = py + 90 + i * 82
        body += f'<circle cx="{px+36}" cy="{yy}" r="12" fill="{RED}"/><text x="{px+36}" y="{yy}" font-size="13" font-weight="700" fill="#fff" text-anchor="middle" dominant-baseline="central">{i+1}</text>'
        words, line, lines = t.split(), "", []
        for wd in words:
            if len(line + " " + wd) > 34:
                lines.append(line); line = wd
            else:
                line = (line + " " + wd).strip()
        lines.append(line)
        for j, ln in enumerate(lines):
            body += f'<text x="{px+60}" y="{yy - 8 + j*19}" font-size="13.5" fill="{INK}" dominant-baseline="central">{escape(ln)}</text>'
    note = f'<text x="40" y="560" font-size="12.5" fill="{MUTED}">Illustrative: the typical manual process this workflow replaces.</text>'
    return svg_doc(W, 590, "As-is process: leads handled by hand",
                   "Before automating, map what really happens today and mark the pain points.", body, note)


if __name__ == "__main__":
    (ROOT / "bpmn/lead-intake-to-be.bpmn").write_text(bpmn_xml(), encoding="utf-8")
    (ROOT / "docs/visuals/bpmn-to-be.svg").write_text(tobe_svg(), encoding="utf-8")
    (ROOT / "docs/visuals/bpmn-as-is.svg").write_text(asis_svg(), encoding="utf-8")
    print("written")
