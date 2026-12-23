from odoo import fields, models


class CrmLead(models.Model):
    _inherit = "crm.lead"

    # Odoo 18 only tracks "phone": keep the old mobile number in the chatter too.
    mobile = fields.Char(tracking=51)

    # Odoo aligns the numbers of a lead and its contact. The conversion only writes
    # the numbers listed in the wizard, where each of them has its own line.

    def _compute_phone(self):
        if not self.env.context.get("phone_numbering_convert"):
            super()._compute_phone()

    def _inverse_phone(self):
        if not self.env.context.get("phone_numbering_convert"):
            super()._inverse_phone()
