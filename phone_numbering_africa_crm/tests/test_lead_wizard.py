from odoo.tests import TransactionCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestLeadWizard(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        groups = "base.group_system,base.group_partner_manager"
        cls.admin = new_test_user(cls.env, login="phone_crm_admin", groups=f"{groups},sales_team.group_sale_manager")
        cls.system_only = new_test_user(cls.env, login="phone_system", groups=groups)
        cls.ci = cls.env.ref("base.ci")
        cls.bj = cls.env.ref("base.bj")

    def _partner(self, phone, country=None, **vals):
        return self.env["res.partner"].create({
            "name": "Awa", "phone": phone, "country_id": country and country.id, **vals,
        })

    def _lead(self, phone, country=None, **vals):
        return self.env["crm.lead"].create({
            "name": "Devis", "phone": phone, "country_id": country and country.id, **vals,
        })

    def _analyze(self, user=None):
        wizard = self.env["phone.numbering.wizard"].with_user(user or self.admin).create({})
        wizard.action_analyze()
        return wizard

    def _line(self, wizard, record):
        return wizard.line_ids.filtered(lambda line: line.record == record)

    def _flush_tracking(self):
        self.env.flush_all()
        self.env.cr.precommit.run()

    def test_leads_without_contact(self):
        ivorian = self._lead("07 12 34 56", self.ci)
        lost = self._lead("97 12 34 56", self.bj, active=False)
        unknown = self._lead("05 12 34 56")
        to_check = self._lead("07 12 34 56 / 05 12 34 56", self.ci)

        wizard = self._analyze()
        self.assertFalse(self._line(wizard, unknown), "no guess without a country")
        self.assertFalse(self._line(wizard, to_check).new_number)
        self.assertEqual(ivorian.phone, "07 12 34 56", "the analysis changes nothing")

        wizard.action_convert()
        self.assertEqual(ivorian.phone_sanitized, "+2250707123456")
        self.assertEqual(lost.phone_sanitized, "+2290197123456")
        self.assertEqual(unknown.phone, "05 12 34 56")
        self.assertEqual(to_check.phone, "07 12 34 56 / 05 12 34 56")

    def test_country_of_the_contact(self):
        company = self._partner(False, self.ci, is_company=True)
        contact = self._partner(False, parent_id=company.id)
        contact.country_id = False
        lead = self._lead("07 12 34 56", partner_id=contact.id)
        lead.country_id = False
        contact.phone = False
        self.assertTrue(self._line(self._analyze(), lead).new_number)

    def test_lead_and_contact(self):
        """Every previewed number is converted, whichever record Odoo synchronizes first."""
        for phone, country in [("07 12 34 56", self.ci), ("22 41 23 45", self.ci), ("97 12 34 56", self.bj)]:
            with self.subTest(phone=phone):
                contact = self._partner(phone, country)
                lead = self._lead(phone, country, partner_id=contact.id)
                wizard = self._analyze()
                new_number = self._line(wizard, contact).new_number
                self.assertEqual(self._line(wizard, lead).new_number, new_number)
                message = wizard.action_convert()["params"]["message"]
                self.assertEqual((contact.phone, lead.phone), (new_number, new_number))
                self.assertIn(str(wizard.ready_count), message)

    def test_contact_left_out(self):
        """Converting a lead never writes on a contact that the preview did not list."""
        no_country = self._partner("07 12 34 56")
        lead = self._lead("07 12 34 56", self.ci, partner_id=no_country.id)
        no_country.country_id = False
        removed = self._partner("97 12 34 56", self.bj)
        lead_of_removed = self._lead("97 12 34 56", self.bj, partner_id=removed.id)

        wizard = self._analyze()
        self.assertFalse(self._line(wizard, no_country))
        self._line(wizard, removed).unlink()
        wizard.action_convert()
        self.env.flush_all()
        self.assertEqual(lead.phone_sanitized, "+2250707123456")
        self.assertEqual(lead_of_removed.phone_sanitized, "+2290197123456")
        self.assertEqual(no_country.phone, "07 12 34 56")
        self.assertEqual(removed.phone, "97 12 34 56")

    def test_lead_left_out(self):
        """Converting a contact never writes on a lead that the wizard does not convert."""
        contact = self._partner("97 12 34 56", self.bj)
        removed = self._lead("97 12 34 56", self.bj, partner_id=contact.id)
        different = self._lead("97 12 34 56", self.bj, partner_id=contact.id)
        # Numbers can differ on old databases; the ORM would align them.
        self.env.flush_all()
        self.env.cr.execute("UPDATE crm_lead SET phone = %s WHERE id = %s", ["+229 01 97 65 43 21", different.id])
        self.env.invalidate_all()

        wizard = self._analyze()
        self.assertFalse(self._line(wizard, different))
        self._line(wizard, removed).unlink()
        wizard.action_convert()
        self.env.flush_all()
        self.env.invalidate_all()
        self.assertEqual(contact.phone, "+229 01 97 12 34 56")
        self.assertEqual(removed.phone, "97 12 34 56")
        self.assertEqual(different.phone, "+229 01 97 65 43 21")

    def test_usual_synchronization_kept(self):
        contact = self._partner("+33 1 23 45 67 89")
        lead = self._lead("+33 1 23 45 67 89", partner_id=contact.id)
        lead.phone = "+33 1 23 45 67 80"
        self.assertEqual(contact.phone, "+33 1 23 45 67 80")
        contact.phone = "+33 1 23 45 67 81"
        self.assertEqual(lead.phone, "+33 1 23 45 67 81")

    def test_administrator_without_crm_rights(self):
        contact = self._partner("07 12 34 56", self.ci)
        lead = self._lead("07 12 34 57", self.ci)
        wizard = self._analyze(self.system_only)
        self.assertTrue(self._line(wizard, contact))
        self.assertNotIn("crm.lead", [line.record._name for line in wizard.line_ids])
        wizard.action_convert()
        self.assertEqual(contact.phone_sanitized, "+2250707123456")
        self.assertEqual(lead.phone, "07 12 34 57")

    def test_old_number_kept_in_chatter(self):
        lead = self._lead("22 41 23 45", self.ci, mobile="07 12 34 56")
        self._flush_tracking()
        self._analyze().action_convert()
        self._flush_tracking()
        tracking = self.env["mail.tracking.value"].search([
            ("mail_message_id.model", "=", "crm.lead"),
            ("mail_message_id.res_id", "=", lead.id),
        ])
        self.assertEqual(lead.mobile, "+225 07 07 12 3456")
        self.assertLessEqual({"22 41 23 45", "07 12 34 56"}, set(tracking.mapped("old_value_char")))

    def test_record_type(self):
        contact = self._partner("07 12 34 56", self.ci)
        lead = self._lead("07 12 34 57", self.ci)
        wizard = self._analyze()
        self.assertEqual(self._line(wizard, contact).record_type, "Contact")
        self.assertEqual(self._line(wizard, lead).record_type, "Lead/Opportunity")
