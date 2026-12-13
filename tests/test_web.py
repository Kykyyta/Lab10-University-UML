import unittest
import app

class WebTests(unittest.TestCase):
    def setUp(self): app.university=app.create_demo()
    def request(self,op,**kwargs):
        return app.process(op,{k:[v] for k,v in kwargs.items()})
    def test_web_ui_workflow(self):
        # Every exposed input form delegates to a corresponding implemented use case.
        self.assertIn("UC01",app.page())
        self.request("UC04",ss_no="EMP010",name="Тестовый декан",email="dean@example.test",kind="admin")
        self.request("UC02",name="Новый факультет",dean_ss_no="EMP010",institute_name="Кафедра 1",address="Корпус 1")
        self.request("UC03",faculty_name="Новый факультет",name="Кафедра 2",address="Корпус 2")
        self.request("UC05",ss_no="EMP002",institute_key="Новый факультет | Кафедра 2")
        self.request("UC06",name="Проект 2",start="2026-01-01",end="2026-12-01")
        self.assertIn("120 ч.",self.request("UC07",ss_no="EMP002",project_name="Проект 2",hours="120"))
        self.request("UC08",course_id="C200",name="Новый курс",weekly_hours="2.5")
        self.request("UC09",ss_no="EMP003",course_id="C200")
        self.assertIn("Новый курс",app.page())
        self.assertIn("120 ч.",app.page())
        self.assertIn("Новый факультет",app.page())
        for uc in app.OPERATIONS:
            self.assertIn('value="'+uc+'"',app.page(uc))
