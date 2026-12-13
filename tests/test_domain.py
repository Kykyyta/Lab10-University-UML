import unittest
from datetime import date
from src.demo import create_demo
from src.domain import Employee, AdministrativeEmployee, ResearchAssociate, Lecturer

class DomainTests(unittest.TestCase):
    def setUp(self):
        self.u=create_demo()
        self.f="Информационные технологии"
        self.i="Информационные системы"
        self.p="Цифровой кампус"

    def test_uc01_summary_and_count(self):
        self.assertEqual(self.u.employee_count(),3)
        self.assertIn("Орлова Мария",self.u.view_summary())
        self.assertIn("Цифровой кампус",self.u.view_summary())
        self.assertIn("C101",self.u.view_summary())

    def test_uc02_faculty_and_dean(self):
        e=self.u.get_employee("EMP002")
        f=self.u.add_faculty("Естественные науки",e.ss_no,"Физика","Корпус 3")
        self.assertIs(f.dean,e)
        self.assertEqual(len(f.institutes),1)
        with self.assertRaises(ValueError):
            self.u.add_faculty("Другая",e.ss_no,"Химия","Корпус 4")

    def test_uc03_add_institute(self):
        i=self.u.add_institute(self.f,"Информационная безопасность","Корпус 3")
        self.assertIs(self.u.get_institute(self.f,i.name),i)
        with self.assertRaises(ValueError): self.u.add_institute(self.f,i.name,"Другой адрес")

    def test_uc04_register_three_categories(self):
        a=self.u.register_employee("EMP004","Иванова Ольга","ivanova@example.test","admin")
        r=self.u.register_employee("EMP005","Сидоров Илья","sidorov@example.test","research","ИИ",self.f,self.i)
        l=self.u.register_employee("EMP006","Соколов Игорь","sokolov@example.test","lecturer","ИИ",self.f,self.i,"C101")
        self.assertIsInstance(a,AdministrativeEmployee)
        self.assertIsInstance(r,ResearchAssociate)
        self.assertIsInstance(l,Lecturer)
        self.assertEqual(len(r.institutes),1)
        self.assertEqual(len(l.courses),1)
        self.assertEqual(self.u.employee_count(),6)
        with self.assertRaises(ValueError): self.u.register_employee("EMP004","Имя","mail@test","admin")
        with self.assertRaises(ValueError): self.u.register_employee("EMP007","Имя","bad","admin")
        with self.assertRaises(TypeError): Employee("E","Имя","mail@test")

    def test_uc05_attach_without_duplicates(self):
        r=self.u.get_employee("EMP002")
        self.u.attach_researcher(r.ss_no,self.f,self.i)
        self.u.attach_researcher(r.ss_no,self.f,self.i)
        self.assertEqual(len(r.institutes),2)
        with self.assertRaises(ValueError): self.u.attach_researcher("EMP001",self.f,self.i)

    def test_uc06_create_project_and_dates(self):
        p=self.u.create_project("НИР",date(2026,1,1),date(2026,3,1))
        self.assertIs(self.u.get_project("НИР"),p)
        with self.assertRaises(ValueError): self.u.create_project("Некорректный",date(2026,3,1),date(2026,1,1))

    def test_uc07_create_and_update_participation(self):
        r=self.u.get_employee("EMP002")
        p=self.u.record_participation(r.ss_no,self.p,120)
        self.assertEqual(p.hours,120)
        self.assertIs(self.u.record_participation(r.ss_no,self.p,150),p)
        self.assertEqual(p.hours,150)
        self.assertEqual(len(r.participations),1)
        with self.assertRaises(ValueError): self.u.record_participation(r.ss_no,self.p,0)
        self.assertEqual(p.hours,150)
        with self.assertRaises(ValueError): self.u.record_participation("EMP001",self.p,15)
        with self.assertRaises(ValueError): self.u.record_participation(r.ss_no,"Не существует",15)

    def test_uc08_course_id_and_hours(self):
        c=self.u.create_course("C103","Базы данных",3.5)
        self.assertIs(self.u.get_course("C103"),c)
        with self.assertRaises(ValueError): self.u.create_course("C103","Дубликат",2)
        with self.assertRaises(ValueError): self.u.create_course("C104","Ошибка",0)

    def test_uc09_assign_course(self):
        c=self.u.create_course("C104","Моделирование",2)
        l=self.u.get_employee("EMP003")
        self.u.assign_course(l.ss_no,c.id)
        self.u.assign_course(l.ss_no,c.id)
        self.assertEqual(l.courses.count(c),1)
        with self.assertRaises(ValueError): self.u.assign_course("EMP002",c.id)

if __name__=="__main__": unittest.main()
