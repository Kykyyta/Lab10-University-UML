"""Render the editable sequence model and validate all call targets against the source AST."""
from pathlib import Path
import json
from html import escape
from uml_tool import ROOT, reverse

model=json.loads((ROOT/"models/sequence-UC07.json").read_text(encoding="utf-8"))
classes={c["name"]:c for c in reverse(ROOT/"src/domain.py")["classes"]}
participants={p["id"]:p for p in model["participants"]}
for msg in model["messages"]:
    if "method" not in msg: continue
    receiver=classes[participants[msg["to"]]["class"]]
    assert msg["method"] in {m["name"] for m in receiver["methods"]}, msg
W,H=1550,850
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
svg.append('''<defs>
<marker id="call" markerWidth="8" markerHeight="8" refX="7.5" refY="4" orient="auto" markerUnits="strokeWidth"><path d="M0,0 L8,4 L0,8 z" fill="#304b64"/></marker>
<marker id="ret" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L7,4 L0,8" fill="none" stroke="#304b64"/></marker>
</defs><rect width="100%" height="100%" fill="#fff"/><g font-family="DejaVu Sans,Arial,sans-serif" fill="#182c40">''')
def text(x,y,label,size=15,anchor="middle",weight="normal"):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}">{escape(label)}</text>')
def line(x1,y1,x2,y2,extra=""):
    svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#304b64" stroke-width="1.6" {extra}/>')
def box(x,y,w,h,fill="#e5f0fb"):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="#56708d" stroke-width="1.5"/>')
text(W/2,35,"Диаграмма последовательностей · "+model["use_case"],26,weight="bold")
text(W/2,64,model["title"]+" — "+model["scenario"],17)
for p in participants.values():
    x=p["x"]
    if p.get("kind")=="actor":
        svg.append(f'<circle cx="{x}" cy="89" r="10" fill="none" stroke="#304b64" stroke-width="2"/>')
        line(x,99,x,122); line(x-18,107,x+18,107); line(x,122,x-15,138); line(x,122,x+15,138)
        text(x,153,"Оператор",14); text(x,171,"университета",14)
        line(x,176,x,820,'stroke-dasharray="7 6"')
    else:
        start=484 if p.get("created") else 88
        height=48; width=270 if p["id"]=="r" else 250
        box(x-width/2,start,width,height)
        text(x,start+29,p["label"],15,weight="bold")
        line(x,start+height,x,820,'stroke-dasharray="7 6"')
# Execution specifications on all lifelines.
box(423,189,14,584,"#b9d7ef")
box(843,410,14,303,"#b9d7ef")
box(1238,532,14,121,"#b9d7ef")
for m in model["messages"]:
    a,b=participants[m["from"]]["x"],participants[m["to"]]["x"]
    y=m["y"]; kind=m.get("kind","call")
    label=m["label"]
    if a==b:
        x=a+7
        svg.append(f'<path d="M{x} {y} H{x+54} V{y+33} H{x}" fill="none" stroke="#304b64" stroke-width="1.6" marker-end="url(#call)"/>')
        text(x+65,y+15,label,14,"start")
    elif kind=="create":
        line(a+7,y,b-125,y,'marker-end="url(#call)"')
        text((a+7+b-125)/2,y-10,label,13)
    else:
        delta=7 if a<b else -7
        start=a+delta if m["from"]!="actor" else a
        end=b-delta if m["to"]!="actor" else b
        attrs='stroke-dasharray="7 5" marker-end="url(#ret)"' if kind=="return" else 'marker-end="url(#call)"'
        line(start,y,end,y,attrs)
        # First long call wraps into the space above.
        if m["from"]=="actor":
            text((start+end)/2,y-28,"record_participation",14)
            text((start+end)/2,y-9,"(ss_no, project_name, hours)",14)
        else:
            text((start+end)/2,y-10,label,14)
svg.append("</g></svg>")
output=ROOT/"diagrams/04-sequence-UC07.svg"
output.write_text("\n".join(svg),encoding="utf-8")
print("OK: все сообщения диаграммы последовательностей соответствуют методам классов.")
