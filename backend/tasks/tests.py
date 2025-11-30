import unittest
from .scoring import calculate_task_score, detect_cycle

class ScoringTests(unittest.TestCase):
    def test_basic_scoring(self):
        t = {'id': '1', 'title': 'A', 'due_date': None, 'estimated_hours': 1, 'importance': 8, 'dependencies': []}
        score, exp = calculate_task_score(t, all_tasks=[t])
        self.assertTrue(score > 0)

    def test_overdue_is_high(self):
        from datetime import date, timedelta
        overdue = date.today() - timedelta(days=2)
        t = {'id':'2', 'title':'B', 'due_date': overdue.strftime('%Y-%m-%d'), 'estimated_hours': 5, 'importance':5, 'dependencies':[]}
        score, _ = calculate_task_score(t, all_tasks=[t])
        self.assertTrue(score >= 90 or score > 50)

    def test_cycle_detection(self):
        a = {'id':'a','dependencies':['b']}
        b = {'id':'b','dependencies':['a']}
        self.assertTrue(detect_cycle([a,b]))

if __name__ == '__main__':
    unittest.main()
