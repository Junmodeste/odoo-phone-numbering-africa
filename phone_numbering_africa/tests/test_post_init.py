from odoo.tests import TransactionCase, tagged

from odoo.addons.phone_numbering_africa.hooks import post_init_hook


@tagged("post_install", "-at_install")
class TestPostInit(TransactionCase):
    def _blacklist_old(self, number, active=True):
        """Insert a number as it was stored before the module, without reformatting it."""
        self.env.cr.execute(
            "INSERT INTO phone_blacklist (number, active) VALUES (%s, %s) RETURNING id", [number, active]
        )
        return self.env["phone.blacklist"].browse(self.env.cr.fetchone()[0])

    def test_blacklist_follows_the_number(self):
        partner = self.env["res.partner"].create({
            "name": "Awa", "phone": "97 12 34 56", "country_id": self.env.ref("base.bj").id,
        })
        self.env.flush_all()
        self.env.cr.execute("UPDATE res_partner SET phone_sanitized = %s WHERE id = %s", ["+22997123456", partner.id])
        self.env.invalidate_all()
        entry = self._blacklist_old("+22997123456")

        post_init_hook(self.env)
        self.env.flush_all()
        self.env.invalidate_all()

        self.assertEqual(entry.number, "+2290197123456")
        self.assertEqual(partner.phone_sanitized, "+2290197123456")
        self.assertTrue(partner.phone_sanitized_blacklisted)
        self.assertIn(partner, self.env["res.partner"].search([("phone_sanitized_blacklisted", "=", True)]))

    def test_current_number_becomes_known(self):
        """A 10-digit Beninese number had no sanitized number before the module."""
        partner = self.env["res.partner"].create({"name": "Koffi", "phone": "+229 01 97 12 34 57"})
        self.env.flush_all()
        self.env.cr.execute("UPDATE res_partner SET phone_sanitized = NULL WHERE id = %s", [partner.id])
        self.env.invalidate_all()
        post_init_hook(self.env)
        self.assertEqual(partner.phone_sanitized, "+2290197123457")

    def test_blacklist_old_and_new_numbers(self):
        old = self._blacklist_old("+22507123456")
        new = self._blacklist_old("+2250707123456", active=False)
        old_unblocked = self._blacklist_old("+22505123456", active=False)
        new_blocked = self._blacklist_old("+2250505123456")
        untouched = self._blacklist_old("+22890123456")

        self.env["phone.blacklist"]._convert_old_numbers()

        self.assertTrue(new.active)
        self.assertFalse(old.active)
        self.assertTrue(new_blocked.active)
        self.assertFalse(old_unblocked.active)
        self.assertEqual(untouched.number, "+22890123456")
