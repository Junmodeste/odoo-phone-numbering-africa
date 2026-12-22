from odoo.exceptions import UserError
from odoo.tests import BaseCase, tagged

from odoo.addons.phone_validation.tools.phone_validation import phone_format


@tagged("post_install", "-at_install")
class TestBeninPatch(BaseCase):
    def test_current_numbers(self):
        self.assertEqual(phone_format("01 97 12 34 56", "BJ", 229), "+229 01 97 12 34 56")
        self.assertEqual(phone_format("+2290121301234", None, None, force_format="E164"), "+2290121301234")

    def test_old_numbers(self):
        self.assertEqual(phone_format("97 12 34 56", "BJ", 229, force_format="E164"), "+2290197123456")
        self.assertEqual(phone_format("+22921301234", None, None, force_format="E164"), "+2290121301234")

    def test_invalid_numbers(self):
        for number in ("02 97 12 34 56", "81 12 34 56", "97 12 34"):
            with self.subTest(number=number), self.assertRaises(UserError):
                phone_format(number, "BJ", 229)

    def test_ivorian_numbers_still_valid(self):
        self.assertEqual(phone_format("0707123456", "CI", 225, force_format="E164"), "+2250707123456")
        self.assertEqual(phone_format("2722412345", "CI", 225, force_format="E164"), "+2252722412345")
