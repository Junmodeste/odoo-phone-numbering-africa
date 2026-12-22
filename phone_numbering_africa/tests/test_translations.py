from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestTranslations(TransactionCase):
    def test_french(self):
        self.env["res.lang"]._activate_lang("fr_FR")
        self.env["ir.module.module"]._load_module_terms(["phone_numbering_africa"], ["fr_FR"])
        wizard = self.env["phone.numbering.wizard"].with_context(lang="fr_FR").create({})
        arch = wizard.get_view(view_type="form")["arch"]
        self.assertIn("Analyser les contacts", arch)
        self.assertIn("rien ne change avant votre confirmation", arch)
        self.assertEqual(wizard.action_convert()["params"]["message"], "0 numéros de téléphone convertis.")
        self.env.flush_all()
        self.env.cr.execute("""
            SELECT f.model, f.name
              FROM ir_model_fields f
              JOIN ir_model_data d ON d.model = 'ir.model.fields' AND d.res_id = f.id
             WHERE d.module = 'phone_numbering_africa' AND f.field_description->>'fr_FR' IS NULL
        """)
        self.assertEqual(self.env.cr.fetchall(), [], "labels without a French translation")
