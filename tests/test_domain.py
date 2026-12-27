import unittest
from decimal import Decimal
from brick_erp.domain import good_quantity, require_available, grade_total, wage, settlement

class DomainTests(unittest.TestCase):
    def test_yield(self):
        self.assertEqual(good_quantity(10000,500),9500)
    def test_reject_exceeds_input(self):
        with self.assertRaises(ValueError): good_quantity(100,101)
    def test_negative(self):
        with self.assertRaises(ValueError): good_quantity(100,-1)
    def test_available(self):
        require_available(100,100)
        with self.assertRaises(ValueError): require_available(101,100)
    def test_zero_dispatch(self):
        with self.assertRaises(ValueError): require_available(0,100)
    def test_balanced_grades(self):
        self.assertEqual(grade_total(100,60,20,10,10),90)
    def test_unbalanced_grades(self):
        with self.assertRaises(ValueError): grade_total(100,60,20,10,11)
    def test_piece_wages(self):
        self.assertEqual(wage("Piece Rate",2250,0,600),Decimal("1350.00"))
    def test_day_wages(self):
        self.assertEqual(wage("Daily Wage",0,0.5,500),Decimal("250.00"))
    def test_no_mixed_basis(self):
        with self.assertRaises(ValueError): wage("Daily Wage",10,1,500)
    def test_days_limit(self):
        with self.assertRaises(ValueError): wage("Daily Wage",0,1.5,500)
    def test_advance_recovery(self):
        self.assertEqual(settlement(5000,2500,2000),Decimal("3000.00"))
    def test_advance_recovery_bound(self):
        with self.assertRaises(ValueError): settlement(5000,2500,2501)
    def test_negative_recovery(self):
        with self.assertRaises(ValueError): settlement(5000,2500,-1)

if __name__=="__main__":
    unittest.main()
