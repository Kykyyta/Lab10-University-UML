"""Предметная модель: реализация автоматически сгенерированного скелета классов."""
from __future__ import annotations
from abc import ABC, abstractmethod
from datetime import date
from typing import Annotated

class University:
    name: str
    faculties: Annotated[list[Faculty], "composition|1|1..*|faculties|source"]
    employees: Annotated[list[Employee], "aggregation|1|1..*|employees|source"]
    projects: Annotated[list[Project], "aggregation|1|0..*|projects|source"]
    courses: Annotated[list[Course], "aggregation|1|0..*|courses|source"]

    def __init__(self, name: str, initial_faculty: Faculty) -> None:
        self.name = name
        self.faculties = [initial_faculty]
        self.employees = [initial_faculty.dean]
        self.projects = []
        self.courses = []

    def employee_count(self) -> int:
        return len(self.employees)

    def get_employee(self, ss_no: str) -> Employee:
        for employee in self.employees:
            if employee.ss_no == ss_no:
                return employee
        raise ValueError("Сотрудник с таким социальным кодом не найден.")

    def get_faculty(self, name: str) -> Faculty:
        for faculty in self.faculties:
            if faculty.name == name:
                return faculty
        raise ValueError("Факультет не найден.")

    def get_institute(self, faculty_name: str, institute_name: str) -> Institute:
        return self.get_faculty(faculty_name).get_institute(institute_name)

    def get_project(self, name: str) -> Project:
        for project in self.projects:
            if project.name == name:
                return project
        raise ValueError("Научный проект не найден.")

    def get_course(self, course_id: str) -> Course:
        for course in self.courses:
            if course.id == course_id:
                return course
        raise ValueError("Курс не найден.")

    def add_faculty(self, name: str, dean_ss_no: str, institute_name: str, address: str) -> Faculty:
        if not name.strip() or any(f.name == name for f in self.faculties):
            raise ValueError("Название факультета пустое или уже занято.")
        dean = self.get_employee(dean_ss_no)
        if any(f.dean is dean for f in self.faculties):
            raise ValueError("Этот сотрудник уже руководит факультетом.")
        faculty = Faculty(name, dean, Institute(institute_name, address))
        self.faculties.append(faculty)
        return faculty

    def add_institute(self, faculty_name: str, name: str, address: str) -> Institute:
        faculty = self.get_faculty(faculty_name)
        institute = Institute(name, address)
        faculty.add_institute(institute)
        return institute

    def register_employee(self, ss_no: str, name: str, email: str, kind: str, field_of_study: str = '', faculty_name: str = '', institute_name: str = '', course_id: str = '') -> Employee:
        if any(e.ss_no == ss_no for e in self.employees):
            raise ValueError("Социальный код уже зарегистрирован.")
        if kind == "admin":
            employee = AdministrativeEmployee(ss_no, name, email)
        elif kind in ("research", "lecturer"):
            institute = self.get_institute(faculty_name, institute_name)
            if kind == "lecturer":
                course = self.get_course(course_id)
                employee = Lecturer(ss_no, name, email, field_of_study, institute, course)
            else:
                employee = ResearchAssociate(ss_no, name, email, field_of_study, institute)
        else:
            raise ValueError("Неизвестная категория сотрудника.")
        self.employees.append(employee)
        return employee

    def attach_researcher(self, ss_no: str, faculty_name: str, institute_name: str) -> None:
        employee = self.get_employee(ss_no)
        if not isinstance(employee, ResearchAssociate):
            raise ValueError("К кафедре прикрепляется только научный сотрудник.")
        institute = self.get_institute(faculty_name, institute_name)
        employee.attach_institute(institute)

    def create_project(self, name: str, start: date, end: date) -> Project:
        if any(p.name == name for p in self.projects):
            raise ValueError("Название проекта уже занято.")
        project = Project(name, start, end)
        self.projects.append(project)
        return project

    def record_participation(self, ss_no: str, project_name: str, hours: int) -> Participation:
        employee = self.get_employee(ss_no)
        if not isinstance(employee, ResearchAssociate):
            raise ValueError("Участником проекта должен быть научный сотрудник.")
        project = self.get_project(project_name)
        return employee.participate(project, hours)

    def create_course(self, course_id: str, name: str, weekly_hours: float) -> Course:
        if any(c.id == course_id for c in self.courses):
            raise ValueError("Номер курса должен быть уникальным.")
        course = Course(course_id, name, weekly_hours)
        self.courses.append(course)
        return course

    def assign_course(self, ss_no: str, course_id: str) -> None:
        employee = self.get_employee(ss_no)
        if not isinstance(employee, Lecturer):
            raise ValueError("Курс можно назначить только преподавателю.")
        employee.assign_course(self.get_course(course_id))

    def view_summary(self) -> str:
        lines = [f"{self.name}: сотрудников — {self.employee_count()}"]
        for faculty in self.faculties:
            lines.append(f"Факультет: {faculty.name}; декан: {faculty.dean.name}")
            for institute in faculty.institutes:
                lines.append(f"  Кафедра: {institute.name}, {institute.address}")
        for employee in self.employees:
            lines.append(f"{employee.ss_no}: {employee.name} ({employee.role()})")
            if isinstance(employee, ResearchAssociate):
                lines.append(f"  Область: {employee.field_of_study}")
                lines.append("  Кафедры: " + ", ".join(i.name for i in employee.institutes))
                for participation in employee.participations:
                    lines.append(f"  Проект: {participation.project.name}, {participation.hours} ч.")
            if isinstance(employee, Lecturer):
                lines.append("  Курсы: " + ", ".join(c.name for c in employee.courses))
        for project in self.projects:
            lines.append(f"Проект: {project.name}; {project.start} — {project.end}")
        for course in self.courses:
            lines.append(f"Курс: {course.id} {course.name}, {course.weekly_hours:g} ч./нед.")
        return "\n".join(lines)


class Faculty:
    name: str
    dean: Annotated[Employee, "association|0..1|1|dean|source"]
    institutes: Annotated[list[Institute], "composition|1|1..*|institutes|source"]

    def __init__(self, name: str, dean: Employee, first_institute: Institute) -> None:
        if not name.strip():
            raise ValueError("Введите название факультета.")
        self.name = name
        self.dean = dean
        self.institutes = [first_institute]

    def add_institute(self, institute: Institute) -> None:
        if any(i.name == institute.name for i in self.institutes):
            raise ValueError("Кафедра с таким названием уже существует на факультете.")
        self.institutes.append(institute)

    def get_institute(self, name: str) -> Institute:
        for institute in self.institutes:
            if institute.name == name:
                return institute
        raise ValueError("Кафедра не найдена.")


class Institute:
    name: str
    address: str

    def __init__(self, name: str, address: str) -> None:
        if not name.strip() or not address.strip():
            raise ValueError("Введите название и адрес кафедры.")
        self.name = name
        self.address = address


class Employee(ABC):
    ss_no: str
    name: str
    email: str

    def __init__(self, ss_no: str, name: str, email: str) -> None:
        if not ss_no.strip() or not name.strip():
            raise ValueError("Введите социальный код и ФИО.")
        if email.count("@") != 1 or not all(email.split("@")) or " " in email:
            raise ValueError("Некорректный электронный адрес.")
        self.ss_no = ss_no
        self.name = name
        self.email = email

    @abstractmethod
    def role(self) -> str:
        raise NotImplementedError


class AdministrativeEmployee(Employee):

    def role(self) -> str:
        return "Административный сотрудник"


class ResearchAssociate(Employee):
    field_of_study: str
    institutes: Annotated[list[Institute], "aggregation|0..*|1..*|affiliated|target"]
    participations: Annotated[list[Participation], "composition|1|0..*|participations|source"]

    def __init__(self, ss_no: str, name: str, email: str, field_of_study: str, first_institute: Institute) -> None:
        super().__init__(ss_no, name, email)
        if not field_of_study.strip():
            raise ValueError("Введите область исследования.")
        self.field_of_study = field_of_study
        self.institutes = [first_institute]
        self.participations = []

    def role(self) -> str:
        return "Научный сотрудник"

    def attach_institute(self, institute: Institute) -> None:
        if institute not in self.institutes:
            self.institutes.append(institute)

    def participate(self, project: Project, hours: int) -> Participation:
        if hours <= 0:
            raise ValueError("Число часов участия должно быть положительным.")
        for participation in self.participations:
            if participation.project is project:
                participation.set_hours(hours)
                return participation
        participation = Participation(project, hours)
        self.participations.append(participation)
        return participation


class Lecturer(ResearchAssociate):
    courses: Annotated[list[Course], "association|0..*|1..*|teaches|source"]

    def __init__(self, ss_no: str, name: str, email: str, field_of_study: str, first_institute: Institute, first_course: Course) -> None:
        super().__init__(ss_no, name, email, field_of_study, first_institute)
        self.courses = [first_course]

    def role(self) -> str:
        return "Преподаватель"

    def assign_course(self, course: Course) -> None:
        if course not in self.courses:
            self.courses.append(course)


class Project:
    name: str
    start: date
    end: date

    def __init__(self, name: str, start: date, end: date) -> None:
        if not name.strip():
            raise ValueError("Введите название проекта.")
        if end < start:
            raise ValueError("Дата окончания не может предшествовать дате начала.")
        self.name = name
        self.start = start
        self.end = end


class Participation:
    project: Annotated[Project, "association|0..*|1|project|source"]
    hours: int

    def __init__(self, project: Project, hours: int) -> None:
        self.project = project
        self.set_hours(hours)

    def set_hours(self, hours: int) -> None:
        if hours <= 0:
            raise ValueError("Число часов участия должно быть положительным.")
        self.hours = hours


class Course:
    id: str
    name: str
    weekly_hours: float

    def __init__(self, course_id: str, name: str, weekly_hours: float) -> None:
        if not course_id.strip() or not name.strip():
            raise ValueError("Введите уникальный номер и название курса.")
        if not (0 < weekly_hours < float("inf")):
            raise ValueError("Продолжительность курса должна быть положительной.")
        self.id = course_id
        self.name = name
        self.weekly_hours = weekly_hours

