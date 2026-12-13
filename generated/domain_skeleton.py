"""Скелет классов, автоматически полученный из models/design.json."""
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
        raise NotImplementedError

    def employee_count(self) -> int:
        raise NotImplementedError

    def get_employee(self, ss_no: str) -> Employee:
        raise NotImplementedError

    def get_faculty(self, name: str) -> Faculty:
        raise NotImplementedError

    def get_institute(self, faculty_name: str, institute_name: str) -> Institute:
        raise NotImplementedError

    def get_project(self, name: str) -> Project:
        raise NotImplementedError

    def get_course(self, course_id: str) -> Course:
        raise NotImplementedError

    def add_faculty(self, name: str, dean_ss_no: str, institute_name: str, address: str) -> Faculty:
        raise NotImplementedError

    def add_institute(self, faculty_name: str, name: str, address: str) -> Institute:
        raise NotImplementedError

    def register_employee(self, ss_no: str, name: str, email: str, kind: str, field_of_study: str = '', faculty_name: str = '', institute_name: str = '', course_id: str = '') -> Employee:
        raise NotImplementedError

    def attach_researcher(self, ss_no: str, faculty_name: str, institute_name: str) -> None:
        raise NotImplementedError

    def create_project(self, name: str, start: date, end: date) -> Project:
        raise NotImplementedError

    def record_participation(self, ss_no: str, project_name: str, hours: int) -> Participation:
        raise NotImplementedError

    def create_course(self, course_id: str, name: str, weekly_hours: float) -> Course:
        raise NotImplementedError

    def assign_course(self, ss_no: str, course_id: str) -> None:
        raise NotImplementedError

    def view_summary(self) -> str:
        raise NotImplementedError


class Faculty:
    name: str
    dean: Annotated[Employee, "association|0..1|1|dean|source"]
    institutes: Annotated[list[Institute], "composition|1|1..*|institutes|source"]

    def __init__(self, name: str, dean: Employee, first_institute: Institute) -> None:
        raise NotImplementedError

    def add_institute(self, institute: Institute) -> None:
        raise NotImplementedError

    def get_institute(self, name: str) -> Institute:
        raise NotImplementedError


class Institute:
    name: str
    address: str

    def __init__(self, name: str, address: str) -> None:
        raise NotImplementedError


class Employee(ABC):
    ss_no: str
    name: str
    email: str

    def __init__(self, ss_no: str, name: str, email: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def role(self) -> str:
        raise NotImplementedError


class AdministrativeEmployee(Employee):

    def role(self) -> str:
        raise NotImplementedError


class ResearchAssociate(Employee):
    field_of_study: str
    institutes: Annotated[list[Institute], "aggregation|0..*|1..*|affiliated|target"]
    participations: Annotated[list[Participation], "composition|1|0..*|participations|source"]

    def __init__(self, ss_no: str, name: str, email: str, field_of_study: str, first_institute: Institute) -> None:
        raise NotImplementedError

    def role(self) -> str:
        raise NotImplementedError

    def attach_institute(self, institute: Institute) -> None:
        raise NotImplementedError

    def participate(self, project: Project, hours: int) -> Participation:
        raise NotImplementedError


class Lecturer(ResearchAssociate):
    courses: Annotated[list[Course], "association|0..*|1..*|teaches|source"]

    def __init__(self, ss_no: str, name: str, email: str, field_of_study: str, first_institute: Institute, first_course: Course) -> None:
        raise NotImplementedError

    def role(self) -> str:
        raise NotImplementedError

    def assign_course(self, course: Course) -> None:
        raise NotImplementedError


class Project:
    name: str
    start: date
    end: date

    def __init__(self, name: str, start: date, end: date) -> None:
        raise NotImplementedError


class Participation:
    project: Annotated[Project, "association|0..*|1|project|source"]
    hours: int

    def __init__(self, project: Project, hours: int) -> None:
        raise NotImplementedError

    def set_hours(self, hours: int) -> None:
        raise NotImplementedError


class Course:
    id: str
    name: str
    weekly_hours: float

    def __init__(self, course_id: str, name: str, weekly_hours: float) -> None:
        raise NotImplementedError

