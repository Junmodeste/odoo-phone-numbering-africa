from odoo.tests import BaseCase, tagged

from odoo.addons.phone_numbering_africa.tools.numbering_plan import convert


@tagged("post_install", "-at_install")
class TestNumberingPlan(BaseCase):
    def test_ivorian_numbers(self):
        for number, expected in [
            ("01 23 45 67", "+2250101234567"),
            ("05 12 34 56", "+2250505123456"),
            ("07 12 34 56", "+2250707123456"),
            ("98 12 34 56", "+2250798123456"),
            # fixed lines: the third digit gives the operator
            ("20 80 12 34", "+2252120801234"),
            ("20 01 23 45", "+2252520012345"),
            ("20 21 23 45", "+2252720212345"),
            ("22 41 23 45", "+2252722412345"),
        ]:
            with self.subTest(number=number):
                self.assertEqual(convert(number, "CI"), expected)

    def test_beninese_numbers(self):
        self.assertEqual(convert("97 12 34 56", "BJ"), "+2290197123456")
        self.assertEqual(convert("21 30 12 34", "BJ"), "+2290121301234")

    def test_written_forms(self):
        for number in ("+225 07 12 34 56", "00225 07123456", "225 07 12 34 56", "07-12-34-56", "07.12.34.56"):
            with self.subTest(number=number):
                self.assertEqual(convert(number, "CI"), "+2250707123456")
        # an explicit calling code is enough, and wins over the country
        self.assertEqual(convert("+229 97 12 34 56"), "+2290197123456")
        self.assertEqual(convert("0022997123456", "CI"), "+2290197123456")
        # national numbers that start like the calling code
        self.assertEqual(convert("22 97 12 34", "BJ"), "+2290122971234")
        self.assertEqual(convert("22 50 12 34", "CI"), "+2252722501234")

    def test_left_alone(self):
        for number, region in [
            ("07 07 12 34 56", "CI"),  # already converted
            ("+229 01 97 12 34 56", "BJ"),
            ("80 00 12 34", "CI"),  # value-added services keep 8 digits
            ("81 12 34 56", "BJ"),
            ("22 11 23 45", "CI"),  # range never assigned
            ("90 12 34 56", "TG"),  # Togo also uses 8 digits
            ("+228 90 12 34 56", "CI"),
            ("07 12 34 56", None),  # country unknown
            ("07 12 34 56 / 05 12 34 56", "CI"),  # two numbers
            ("07 12 34 56 poste 12", "CI"),
            ("07 12 34", "CI"),
            ("", "CI"),
        ]:
            with self.subTest(number=number, region=region):
                self.assertIsNone(convert(number, region))
