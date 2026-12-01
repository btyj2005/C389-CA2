import unittest
from datetime import date
from decimal import Decimal
from logic import streak, weekly, money, seed, valid_webhook, missed_yesterday
class TestLogic(unittest.TestCase):
    def setUp(self): self.today=date(2026,12,1)
    def test_streak(self):
        self.assertEqual(streak(['2026-11-29','2026-11-30'],self.today),2)
        self.assertEqual(streak(['2026-11-29','2026-12-01','2026-12-01'],self.today),1)
        self.assertEqual(streak([],self.today),0)
    def test_missed(self):
        self.assertTrue(missed_yesterday({'start':'2026-11-30','days':[]},self.today))
        self.assertFalse(missed_yesterday({'start':'2026-12-01','days':[]},self.today))
    def test_week(self):
        h,e=seed(self.today); self.assertEqual(weekly(h,self.today)[-1][1:],(2,4))
        self.assertEqual(weekly([],self.today)[0][1:],(0,0))
    def test_money(self):
        h,e=seed(self.today); self.assertEqual(money(e,'2026-12'),Decimal('22.60'))
    def test_url(self):
        self.assertTrue(valid_webhook('https://n8n.example.org/webhook/abc/chat'))
        self.assertFalse(valid_webhook('https://n8n.example.org/webhook-test/abc/chat'))
        self.assertFalse(valid_webhook('javascript:alert(1)'))
        self.assertFalse(valid_webhook('https://user:secret@host/webhook/a/chat'))
if __name__=='__main__': unittest.main()
