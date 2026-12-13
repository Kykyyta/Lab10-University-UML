"""Учебный веб-интерфейс для UML-модели. Запуск: python app.py."""
from datetime import date
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse
from src.demo import create_demo
from src.domain import ResearchAssociate, Lecturer

university = create_demo()

# Каждая операция формы соответствует ровно одному прецеденту.
OPERATIONS = {
    "UC02": ("Добавить факультет и назначить декана", [
        ("name","Название факультета","text"), ("dean_ss_no","Социальный код декана","employee"),
        ("institute_name","Первая кафедра","text"), ("address","Адрес кафедры","text")]),
    "UC03": ("Добавить кафедру", [("faculty_name","Факультет","faculty"), ("name","Название кафедры","text"), ("address","Адрес кафедры","text")]),
    "UC04": ("Зарегистрировать сотрудника", [
        ("ss_no","Социальный код","text"), ("name","ФИО","text"), ("email","Электронная почта","email"),
        ("kind","Категория","kind"), ("field_of_study","Область исследования (для научных сотрудников)","text"),
        ("institute_key","Кафедра (для научных сотрудников)","institute"), ("course_id","Первый курс (для преподавателя)","course")]),
    "UC05": ("Прикрепить научного сотрудника к кафедре", [("ss_no","Научный сотрудник","research"), ("institute_key","Кафедра","institute")]),
    "UC06": ("Создать научный проект", [("name","Название проекта","text"), ("start","Дата начала","date"), ("end","Дата окончания","date")]),
    "UC07": ("Указать участие в научном проекте", [("ss_no","Научный сотрудник","research"), ("project_name","Проект","project"), ("hours","Количество часов","number")]),
    "UC08": ("Создать учебный курс", [("course_id","Уникальный ID курса","text"), ("name","Название курса","text"), ("weekly_hours","Часов в неделю","decimal")]),
    "UC09": ("Назначить преподавателя на курс", [("ss_no","Преподаватель","lecturer"), ("course_id","Курс","course")]),
}

def options(kind):
    u = university
    if kind in ("employee","research","lecturer"):
        return [(e.ss_no,f"{e.name} — {e.ss_no}") for e in u.employees if kind=="employee" or (kind=="research" and isinstance(e,ResearchAssociate)) or (kind=="lecturer" and isinstance(e,Lecturer))]
    if kind=="faculty": return [(f.name,f.name) for f in u.faculties]
    if kind=="institute": return [(f"{f.name} | {i.name}",f"{f.name} / {i.name}") for f in u.faculties for i in f.institutes]
    if kind=="course": return [(c.id,f"{c.id} — {c.name}") for c in u.courses]
    if kind=="project": return [(p.name,p.name) for p in u.projects]
    if kind=="kind": return [("admin","Административный сотрудник"),("research","Научный сотрудник"),("lecturer","Преподаватель")]
    return []

def process(operation, data):
    u=university
    v=lambda key: data.get(key,[""])[0].strip()
    def location():
        return v("institute_key").split(" | ",1) if " | " in v("institute_key") else ("","")
    if operation=="UC02": u.add_faculty(v("name"),v("dean_ss_no"),v("institute_name"),v("address"))
    elif operation=="UC03": u.add_institute(v("faculty_name"),v("name"),v("address"))
    elif operation=="UC04":
        faculty,institute=location()
        u.register_employee(v("ss_no"),v("name"),v("email"),v("kind"),v("field_of_study"),faculty,institute,v("course_id"))
    elif operation=="UC05":
        faculty,institute=location()
        u.attach_researcher(v("ss_no"),faculty,institute)
    elif operation=="UC06": u.create_project(v("name"),date.fromisoformat(v("start")),date.fromisoformat(v("end")))
    elif operation=="UC07":
        p=u.record_participation(v("ss_no"),v("project_name"),int(v("hours")))
        return f"Участие сохранено: {u.get_employee(v('ss_no')).name}, проект «{p.project.name}», {p.hours} ч."
    elif operation=="UC08": u.create_course(v("course_id"),v("name"),float(v("weekly_hours")))
    elif operation=="UC09": u.assign_course(v("ss_no"),v("course_id"))
    else: raise ValueError("Неизвестная операция.")
    return OPERATIONS[operation][0]+": выполнено."

CSS = """
*{box-sizing:border-box}body{margin:0;font-family:system-ui,Arial,sans-serif;color:#183047;background:#f1f5f9;font-size:15px}
header{background:#133451;color:white;padding:26px 38px} header h1{font-size:27px;margin:5px 0 7px} header p{margin:0;color:#c1d8eb;font-size:14px}
main{max-width:1480px;margin:0 auto;padding:24px 28px}.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:20px}
.metric,.panel{background:white;border:1px solid #d9e2ec;border-radius:12px;box-shadow:0 2px 5px #13345108}
.metric{padding:17px 22px}.metric b{font-size:30px;display:block;color:#0f5c88}.metric span{font-size:13px;color:#52687c}
.grid{display:grid;grid-template-columns:380px 1fr;gap:18px;align-items:start}.panel{padding:20px;margin-bottom:17px}
h2{font-size:19px;margin:0 0 14px}h3{font-size:16px;margin:18px 0 8px}
nav a{display:block;color:#36546e;text-decoration:none;padding:9px 10px;border-radius:6px;margin:2px 0;line-height:1.25}
nav a:hover,nav a.selected{background:#dceefe;color:#0b527c;font-weight:650}
label{display:block;font-size:13px;font-weight:600;margin:11px 0 4px}input,select{width:100%;border:1px solid #afc2d1;border-radius:6px;background:white;padding:9px;font-size:14px;color:#183047}
button{background:#135d8b;color:white;border:0;border-radius:6px;padding:11px 16px;margin-top:15px;font-size:14px;font-weight:650;cursor:pointer}
table{border-collapse:collapse;width:100%;font-size:13px}th{text-align:left;background:#edf4f9;color:#49647c}th,td{padding:8px 7px;border-bottom:1px solid #e4edf4;vertical-align:top}
.status{padding:12px 15px;margin:0 0 16px;border-radius:8px;font-weight:600;background:#dff4e8;color:#175c39}.error{background:#fbe6e5;color:#9a2824}
.muted{color:#667e90;font-size:13px}.tag{background:#e9f4fa;padding:3px 7px;border-radius:5px;color:#155b84;font-size:12px}
footer{font-size:12px;color:#667e90;margin-top:8px} @media(max-width:900px){.grid{grid-template-columns:1fr}.metrics{grid-template-columns:repeat(2,1fr)}}
"""

def page(operation="UC07", message="", error=False):
    u=university
    operation=operation if operation in OPERATIONS else "UC07"
    form_title, fields=OPERATIONS[operation]
    nav="".join(f'<a class="{"selected" if key==operation else ""}" href="/?op={key}">{key} · {escape(value[0])}</a>' for key,value in OPERATIONS.items())
    controls=[]
    for key,label,kind in fields:
        if kind in ("employee","research","lecturer","faculty","institute","course","project","kind"):
            opts="".join(f'<option value="{escape(value, quote=True)}">{escape(text)}</option>' for value,text in options(kind))
            control=f'<select name="{key}" id="{key}"><option value="">Выберите…</option>{opts}</select>'
        else:
            attr='type="number" step="0.1" min="0.1"' if kind=="decimal" else ('type="number" min="1"' if kind=="number" else f'type="{kind}"')
            control=f'<input {attr} name="{key}" id="{key}">'
        controls.append(f'<label for="{key}">{escape(label)}</label>'+control)
    metrics="".join(f'<div class="metric"><b>{value}</b><span>{name}</span></div>' for value,name in [(u.employee_count(),"Сотрудников"),(len(u.faculties),"Факультетов"),(len(u.projects),"Научных проектов"),(len(u.courses),"Учебных курсов")])
    rows=[]
    for e in u.employees:
        institutes=", ".join(i.name for i in e.institutes) if isinstance(e,ResearchAssociate) else "—"
        research=e.field_of_study if isinstance(e,ResearchAssociate) else "—"
        courses=", ".join(c.id for c in e.courses) if isinstance(e,Lecturer) else "—"
        rows.append(f"<tr><td><b>{escape(e.name)}</b><br><span class='muted'>{escape(e.ss_no)} · {escape(e.email)}</span></td><td>{escape(e.role())}</td><td>{escape(institutes)}<br><span class='muted'>{escape(research)}</span></td><td>{escape(courses)}</td></tr>")
    faculty_rows="".join(f"<tr><td>{escape(f.name)}</td><td>{escape(f.dean.name)}</td><td>{escape(i.name)}</td><td>{escape(i.address)}</td></tr>" for f in u.faculties for i in f.institutes)
    project_rows="".join(f"<tr><td>{escape(p.name)}</td><td>{p.start:%d.%m.%Y} – {p.end:%d.%m.%Y}</td></tr>" for p in u.projects)
    participation_rows="".join(f"<tr><td>{escape(e.name)}</td><td>{escape(p.project.name)}</td><td><b>{p.hours} ч.</b></td></tr>" for e in u.employees if isinstance(e,ResearchAssociate) for p in e.participations)
    course_rows="".join(f"<tr><td>{escape(c.id)}</td><td>{escape(c.name)}</td><td>{c.weekly_hours:g} ч.</td></tr>" for c in u.courses)
    status=f'<div role="status" class="status {"error" if error else ""}">{escape(message)}</div>' if message else ""
    return f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Университетская ИС — ЛР 10</title><style>{CSS}</style></head><body>
    <header><p>ЛАБОРАТОРНАЯ РАБОТА № 10 · UML</p><h1>Университетская информационная система</h1><p>Учёт научно-педагогического состава, проектов и учебных курсов</p></header>
    <main>{metrics}{status}<div class="grid"><aside>
    <div class="panel"><h2>Операции</h2><nav>{nav}</nav></div>
    <div class="panel"><span class="tag">{operation}</span><h3>{escape(form_title)}</h3><form method="post"><input type="hidden" name="operation" value="{operation}">{''.join(controls)}<button type="submit">Выполнить</button></form></div>
    </aside><section>
    <div class="panel"><h2>UC01 · Реестр сотрудников</h2><table><thead><tr><th>Сотрудник / код / e-mail</th><th>Категория</th><th>Кафедры / область</th><th>Курсы</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
    <div class="panel"><h2>Участие в научных проектах</h2><table><thead><tr><th>Сотрудник</th><th>Проект</th><th>Часы</th></tr></thead><tbody>{participation_rows}</tbody></table>
    <h3>Научные проекты</h3><table><thead><tr><th>Название</th><th>Период</th></tr></thead><tbody>{project_rows}</tbody></table></div>
    <div class="panel"><h2>Организационная структура</h2><table><thead><tr><th>Факультет</th><th>Декан</th><th>Кафедра</th><th>Адрес</th></tr></thead><tbody>{faculty_rows}</tbody></table></div>
    <div class="panel"><h2>Учебные курсы</h2><table><thead><tr><th>ID</th><th>Название</th><th>Часов в неделю</th></tr></thead><tbody>{course_rows}</tbody></table></div>
    <div class="panel"><details><summary>Сводка в текстовом виде</summary><pre style="white-space:pre-wrap">{escape(u.view_summary())}</pre></details></div></section></div><footer>Учебный прототип · Демонстрационные данные хранятся в памяти до перезапуска.</footer></main></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def respond(self, body):
        content=body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Content-Length",str(len(content)))
        self.end_headers()
        self.wfile.write(content)
    def do_GET(self):
        op=parse_qs(urlparse(self.path).query).get("op",["UC07"])[0]
        self.respond(page(op))
    def do_POST(self):
        data=parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8"),keep_blank_values=True)
        op=data.get("operation",["UC07"])[0]
        try: self.respond(page(op,process(op,data)))
        except ValueError as exc: self.respond(page(op,str(exc),True))

if __name__=="__main__":
    print("Университетская ИС: http://127.0.0.1:8000", flush=True)
    HTTPServer(("127.0.0.1",8000),Handler).serve_forever()
