from odoo.exceptions import AccessError
from odoo.tests import Form, TransactionCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestPhoneNumberingWizard(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.admin = new_test_user(cls.env, login="phone_admin", groups="base.group_system,base.group_partner_manager")
        cls.ci = cls.env.ref("base.ci")
        cls.bj = cls.env.ref("base.bj")

    def _partner(self, phone, country=None, **vals):
        return self.env["res.partner"].create({
            "name": phone, "phone": phone, "country_id": country and country.id, **vals,
        })

    def _analyze(self, country=None):
        wizard = self.env["phone.numbering.wizard"].with_user(self.admin).create({"country_id": country and country.id})
        wizard.action_analyze()
        return wizard

    def _line(self, wizard, partner):
        return wizard.line_ids.filtered(lambda line: line.record == partner)

    def test_convert(self):
        ivorian = self._partner("07 12 34 56", self.ci)
        fixed = self._partner("+225 22 41 23 45")
        beninese = self._partner("97123456", self.bj, active=False)
        current = self._partner("+225 07 07 12 34 56", self.ci)
        togolese = self._partner("90 12 34 56", self.env.ref("base.tg"))

        wizard = self._analyze()
        self.assertEqual(self._line(wizard, ivorian).new_number, "+225 07 07 12 3456")
        self.assertEqual(ivorian.phone, "07 12 34 56", "the analysis changes nothing")
        self.assertFalse(self._line(wizard, current) | self._line(wizard, togolese))

        wizard.action_convert()
        self.assertEqual(ivorian.phone, "+225 07 07 12 3456")
        self.assertEqual(ivorian.phone_sanitized, "+2250707123456")
        self.assertEqual(fixed.phone, "+225 27 22 4 12345")
        self.assertEqual(beninese.phone, "+229 01 97 12 34 56")
        self.assertEqual(current.phone, "+225 07 07 12 34 56")
        self.assertEqual(togolese.phone, "90 12 34 56")

        converted = ivorian | fixed | beninese
        second = self._analyze()
        for partner in converted:
            self.assertFalse(self._line(second, partner), "a second run finds nothing")

    def test_country(self):
        company = self._partner("+225 27 22 41 23 45", self.ci, is_company=True)
        child = self._partner("05 12 34 56", parent_id=company.id)
        child.country_id = False
        unknown = self._partner("05 12 34 57")

        wizard = self._analyze()
        self.assertEqual(self._line(wizard, child).new_number, "+225 05 05 12 3456")
        self.assertFalse(self._line(wizard, unknown), "no guess without a country")
        self.assertEqual(self._line(self._analyze(self.bj), unknown).new_number, False)
        self.assertEqual(self._line(self._analyze(self.ci), unknown).new_number, "+225 05 05 12 3457")

    def test_review(self):
        for phone in ("80 00 12 34", "07 12 34 56 / 05 12 34 56", "07 12 34 56 Awa", "07 12 34"):
            with self.subTest(phone=phone):
                partner = self._partner(phone, self.ci)
                wizard = self._analyze()
                self.assertEqual(self._line(wizard, partner).new_number, False)
                self.assertTrue(wizard.review_count)
                wizard.action_convert()
                self.assertEqual(partner.phone, phone)

    def test_removed_line_and_later_edit(self):
        removed = self._partner("07 12 34 56", self.ci)
        edited = self._partner("07 12 34 57", self.ci)
        wizard = self._analyze()
        with Form(wizard) as form:
            index = wizard.line_ids.ids.index(self._line(wizard, removed).id)
            form.line_ids.remove(index=index)
        edited.phone = "+33 1 23 45 67 89"
        wizard.action_convert()
        self.assertEqual(removed.phone, "07 12 34 56")
        self.assertEqual(edited.phone, "+33 1 23 45 67 89")

    def test_deleted_contact(self):
        deleted = self._partner("07 12 34 56", self.ci)
        kept = self._partner("07 12 34 57", self.ci)
        wizard = self._analyze()
        deleted.unlink()
        wizard.action_convert()
        self.assertEqual(kept.phone, "+225 07 07 12 3457")

    def test_old_number_kept_in_chatter(self):
        partner = self._partner("07 12 34 56", self.ci)
        self.env.flush_all()
        self.env.cr.precommit.run()
        self._analyze().action_convert()
        self.env.flush_all()
        self.env.cr.precommit.run()
        tracking = self.env["mail.tracking.value"].search([
            ("mail_message_id.model", "=", "res.partner"),
            ("mail_message_id.res_id", "=", partner.id),
        ])
        self.assertIn("07 12 34 56", tracking.mapped("old_value_char"))

    def test_mobile(self):
        partner = self._partner("22 41 23 45", self.ci, mobile="07 12 34 56")
        self.env.flush_all()
        self.env.cr.precommit.run()
        self._analyze().action_convert()
        self.assertEqual(partner.phone, "+225 27 22 4 12345")
        self.assertEqual(partner.mobile, "+225 07 07 12 3456")
        self.env.flush_all()
        self.env.cr.precommit.run()
        tracking = self.env["mail.tracking.value"].search([
            ("mail_message_id.model", "=", "res.partner"),
            ("mail_message_id.res_id", "=", partner.id),
        ])
        self.assertLessEqual({"22 41 23 45", "07 12 34 56"}, set(tracking.mapped("old_value_char")))

    def test_access(self):
        user = new_test_user(self.env, login="phone_user", groups="base.group_user,base.group_partner_manager")
        with self.assertRaises(AccessError):
            self.env["phone.numbering.wizard"].with_user(user).create({})
