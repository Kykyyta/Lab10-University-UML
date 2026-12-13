"""Демонстрационные данные, не содержащие реальных персональных сведений."""
from datetime import date
from .domain import AdministrativeEmployee, Faculty, Institute, University

def create_demo() -> University:
    dean = AdministrativeEmployee("EMP001", "Петрова Анна", "petrova@example.test")
    institute = Institute("Информационные системы", "Учебный корпус 1, ауд. 205")
    university = University("Университетская информационная система", Faculty("Информационные технологии", dean, institute))
    university.add_institute("Информационные технологии", "Прикладная математика", "Учебный корпус 2, ауд. 101")
    university.create_course("C101", "Проектирование информационных систем", 4)
    university.create_course("C102", "Программирование", 6)
    university.register_employee("EMP002", "Смирнов Алексей", "smirnov@example.test", "research", "Анализ данных", "Информационные технологии", "Прикладная математика")
    university.register_employee("EMP003", "Орлова Мария", "orlova@example.test", "lecturer", "Информационные системы", "Информационные технологии", "Информационные системы", "C101")
    university.attach_researcher("EMP003", "Информационные технологии", "Прикладная математика")
    university.assign_course("EMP003", "C102")
    university.create_project("Цифровой кампус", date(2026, 9, 1), date(2027, 6, 30))
    university.record_participation("EMP003", "Цифровой кампус", 80)
    return university

if __name__ == "__main__":
    print(create_demo().view_summary())
