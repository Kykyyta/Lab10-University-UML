"""Forward engineering and reverse engineering for the domain UML model.

The source of the forward pass is models/design.json.
The reverse pass reads only Python AST (never the design model).
Relationship metadata is embedded in the source's Annotated declarations.
Graphviz renders editable DOT diagrams into SVG and PNG.
"""
from __future__ import annotations
import argparse
import ast
import html
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"
DIAGRAMS = ROOT / "diagrams"

def read_model(path):
    return json.loads(path.read_text(encoding="utf-8"))

def forward(model, output):
    lines = [
        '"""Скелет классов, автоматически полученный из models/design.json."""',
        "from __future__ import annotations",
        "from abc import ABC, abstractmethod",
        "from datetime import date",
        "from typing import Annotated",
        "",
    ]
    for cls in model["classes"]:
        base = f"({cls['base']})" if cls["base"] else ""
        lines += [f"class {cls['name']}{base}:"]
        for field in cls["fields"]:
            lines.append(f"    {field['name']}: {field['type']}")
        for method in cls["methods"]:
            lines.append("")
            if method["abstract"]:
                lines.append("    @abstractmethod")
            lines.extend([f"    def {method['name']}({method['args']}) -> {method['return']}:",
                          "        raise NotImplementedError"])
        lines.extend(["", ""])
    output.write_text("\n".join(lines), encoding="utf-8")

def reverse(source):
    tree = ast.parse(source.read_text(encoding="utf-8"))
    classes = []
    for cls in [n for n in tree.body if isinstance(n, ast.ClassDef)]:
        fields, methods = [], []
        for node in cls.body:
            if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                fields.append({"name":node.target.id, "type":ast.unparse(node.annotation)})
            elif isinstance(node, ast.FunctionDef):
                methods.append({
                    "name":node.name, "args":ast.unparse(node.args),
                    "return":ast.unparse(node.returns) if node.returns else "None",
                    "abstract":any(ast.unparse(d) == "abstractmethod" for d in node.decorator_list),
                })
        classes.append({
            "name":cls.name, "base":ast.unparse(cls.bases[0]) if cls.bases else None,
            "abstract":any(m["abstract"] for m in methods), "fields":fields, "methods":methods,
        })
    return {"classes":classes}

def normalized(model):
    # Python AST normalization eliminates irrelevant quotation differences.
    result = json.loads(json.dumps(model))
    for c in result["classes"]:
        for f in c["fields"]:
            f["type"] = ast.unparse(ast.parse(f["type"], mode="eval").body)
        for m in c["methods"]:
            m["args"] = ast.unparse(ast.parse(f"def tmp({m['args']}): pass").body[0].args)
    return result

def relationship(annotation):
    expr = ast.parse(annotation, mode="eval").body
    if isinstance(expr, ast.Subscript) and ast.unparse(expr.value) == "Annotated":
        real, metadata = expr.slice.elts
        target = real.slice.id if isinstance(real, ast.Subscript) else real.id
        kind, left, right, label, diamond = ast.literal_eval(metadata).split("|")
        return target, kind, left, right, label, diamond
    return None

def visible_type(annotation):
    expr = ast.parse(annotation, mode="eval").body
    if isinstance(expr, ast.Subscript) and ast.unparse(expr.value) == "Annotated":
        return ast.unparse(expr.slice.elts[0])
    return annotation

def method_label(method):
    parsed = ast.parse(f"def f({method['args']}): pass").body[0].args
    params = []
    for p in parsed.args:
        if p.arg != "self":
            params.append(f"{p.arg}: {ast.unparse(p.annotation)}" if p.annotation else p.arg)
    # Constructors and long operations wrap their arguments onto separate lines.
    display = method["name"] + "(" + ", ".join(params) + "): " + method["return"]
    if len(display) > 57 and params:
        chunks, current = [], ""
        for p in params:
            if current and len(current) + len(p) > 42:
                chunks.append(current)
                current = p
            else:
                current += (", " if current else "") + p
        chunks.append(current)
        display = method["name"] + "(" + ",\n    ".join(chunks) + "): " + method["return"]
    return "+ " + display

def label_row(value):
    return html.escape(value).replace("\n", '<BR ALIGN="LEFT"/>')

def class_dot(model, title):
    lines = [
        "digraph UML {",
        'graph [rankdir=TB, bgcolor="white", pad="0.30", nodesep="0.60", ranksep="0.90", splines=polyline, fontname="DejaVu Sans", fontsize=22, labelloc=t, label="' + title + '"];',
        'node [shape=plain, fontname="DejaVu Sans", fontsize=11];',
        'edge [fontname="DejaVu Sans", fontsize=10, color="#34465a", arrowsize=0.8, labelfontcolor="#34465a"];',
    ]
    for c in model["classes"]:
        head = ("«abstract»<BR/>" if c["abstract"] else "") + c["name"]
        fields = '<BR ALIGN="LEFT"/>'.join(label_row("+ " + f["name"] + ": " + visible_type(f["type"])) for f in c["fields"]) or " "
        methods = '<BR ALIGN="LEFT"/>'.join(label_row(method_label(m)) for m in c["methods"]) or " "
        label = f'<TABLE BORDER="1" CELLBORDER="1" CELLSPACING="0" CELLPADDING="7" COLOR="#53647c"><TR><TD BGCOLOR="#dce9f8"><B>{head}</B></TD></TR><TR><TD ALIGN="LEFT" BGCOLOR="#f5f9fd">{fields}</TD></TR><TR><TD ALIGN="LEFT">{methods}</TD></TR></TABLE>'
        lines.append(f'{c["name"]} [label=<{label}>];')
    # The UML generalization triangle points to the base class.
    for c in model["classes"]:
        if c["base"] and c["base"] != "ABC":
            lines.append(f'{c["base"]} -> {c["name"]} [dir=back, arrowtail=empty, arrowhead=none, weight=6];')
    for c in model["classes"]:
        for f in c["fields"]:
            r = relationship(f["type"])
            if not r:
                continue
            target, kind, left, right, label, diamond = r
            tail = head = "none"
            direction = "none"
            if kind in ("composition", "aggregation"):
                arrow = "diamond" if kind == "composition" else "odiamond"
                direction = "both"
                if diamond == "source": tail = arrow
                else: head = arrow
            # Every association is derived from the actual typed field.
            lines.append(f'{c["name"]} -> {target} [dir={direction}, arrowtail={tail}, arrowhead={head}, label="{label}", taillabel="{left}", headlabel="{right}", labeldistance=2.2, labelangle=38];')
    lines += [
        "{rank=same; Faculty; Employee; Project; Course;}",
        "{rank=same; Institute; AdministrativeEmployee; ResearchAssociate;}",
        "{rank=same; Participation; Lecturer;}",
        "Faculty -> Employee -> Project -> Course [style=invis, weight=10];",
        "Institute -> AdministrativeEmployee -> ResearchAssociate [style=invis, weight=10];",
        "Participation -> Lecturer [style=invis, weight=10];",
        "}"]
    return "\n".join(lines)+"\n"

def render_dot(stem, content=None):
    path = DIAGRAMS / (stem+".dot")
    if content is not None:
        path.write_text(content, encoding="utf-8")
    for fmt in ("svg","png"):
        subprocess.run(["dot",f"-T{fmt}",str(path),"-o",str(DIAGRAMS/(stem+"."+fmt))],check=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["forward","reverse","verify","render"])
    args = parser.parse_args()
    if args.mode == "forward":
        model=read_model(MODELS/"design.json")
        forward(model, ROOT/"generated/domain_skeleton.py")
        render_dot("01-class-design",class_dot(model,"Диаграмма классов — проектная модель"))
        print("Forward engineering: generated/domain_skeleton.py")
    elif args.mode == "reverse":
        model=reverse(ROOT/"src/domain.py")
        (MODELS/"reverse.json").write_text(json.dumps(model,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        render_dot("02-class-reverse",class_dot(model,"Диаграмма классов — реинжиниринг Python"))
        print(f"Reverse engineering: {len(model['classes'])} классов извлечено из AST")
    elif args.mode == "verify":
        model=reverse(ROOT/"src/domain.py")
        assert normalized(model)==normalized(read_model(MODELS/"design.json")), "Model/code divergence"
        assert normalized(model)==normalized(read_model(MODELS/"reverse.json")), "Stale reverse model"
        print("OK: состав классов, поля, методы, наследование и отношения совпадают")
    else:
        for path in sorted(DIAGRAMS.glob("*.dot")):
            render_dot(path.stem)

if __name__=="__main__":
    main()
