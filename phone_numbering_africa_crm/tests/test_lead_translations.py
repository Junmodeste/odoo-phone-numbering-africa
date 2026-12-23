from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestLeadTranslations(TransactionCase):
    def test_french(self):
        self.env["res.lang"]._activate_lang("fr_FR")
        self.env["ir.module.module"]._load_module_terms(["phone_numbering_africa_crm"], ["fr_FR"])
        menu = self.env.ref("phone_numbering_africa_crm.phone_numbering_wizard_menu").with_context(lang="fr_FR")
        self.assertEqual(menu.name, "Convertir les anciens numéros")
        self.env["crm.lead"].create({
            "name": "Devis", "phone": "07 12 34 56", "country_id": self.env.ref("base.ci").id,
        })
        wizard = self.env["phone.numbering.wizard"].with_context(lang="fr_FR").create({})
        wizard.action_analyze()
        self.assertIn("Piste/opportunité", wizard.line_ids.mapped("record_type"))
        self.env.flush_all()
        self.env.cr.execute("""
            SELECT f.model, f.name
              FROM ir_model_fields f
              JOIN ir_model_data d ON d.model = 'ir.model.fields' AND d.res_id = f.id
             WHERE d.module = 'phone_numbering_africa_crm' AND f.field_description->>'fr_FR' IS NULL
        """)
        self.assertEqual(self.env.cr.fetchall(), [], "labels without a French translation")
