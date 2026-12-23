from odoo import api, fields, models


class PhoneNumberingWizard(models.TransientModel):
    _inherit = "phone.numbering.wizard"

    @api.model
    def _get_model_names(self):
        return [*super()._get_model_names(), "crm.lead"]

    def _get_country(self, record):
        if record._name == "crm.lead":
            return record.country_id or super()._get_country(record.partner_id)
        return super()._get_country(record)

    def _prepare_model_line_values(self, model_name):
        # An administrator without CRM rights still converts the contacts.
        if model_name == "crm.lead" and not self.env["crm.lead"].has_access("write"):
            return []
        return super()._prepare_model_line_values(model_name)

    def action_convert(self):
        self = self.with_context(phone_numbering_convert=True)
        action = super(PhoneNumberingWizard, self).action_convert()
        # Settle the leads of the converted contacts while the context is there.
        self.env["crm.lead"].flush_model(["phone"])
        return action


class PhoneNumberingWizardLine(models.TransientModel):
    _inherit = "phone.numbering.wizard.line"

    record_type = fields.Char(string="Type", compute="_compute_record_type")

    @api.depends("record")
    def _compute_record_type(self):
        labels = dict(self._selection_record())
        for line in self:
            line.record_type = labels.get(line.record._name) if line.record else False
