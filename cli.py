"""Консольный ввод/вывод: сценарий UC07 для демонстрации модели."""
from src.demo import create_demo

def main():
    u=create_demo()
    print("ЛАБОРАТОРНАЯ РАБОТА № 10 · UML / обратный инжиниринг")
    print(u.name)
    print("UC07 — Указать участие в научном проекте")
    print("Демонстрационные сотрудники: EMP002 — Смирнов Алексей; EMP003 — Орлова Мария")
    print("Доступный проект: Цифровой кампус")
    try:
        ss_no=input("Социальный код сотрудника: ").strip()
        project=input("Название проекта: ").strip()
        hours=int(input("Количество часов: "))
        p=u.record_participation(ss_no,project,hours)
    except ValueError as exc:
        print("Ошибка:",exc)
        return 1
    print(f"Успешно: {u.get_employee(ss_no).name} — {p.project.name}, {p.hours} ч.")
    print()
    print(u.view_summary())
    return 0
if __name__=="__main__":
    raise SystemExit(main())
