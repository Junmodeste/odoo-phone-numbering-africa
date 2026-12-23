from odoo import models


class CrmLead(models.Model):
    _inherit = "crm.lead"

    def _inverse_phone(self):
        # The conversion only writes the numbers listed in the wizard: a contact
        # has its own line there, or was left out on purpose.
        if not self.env.context.get("phone_numbering_convert"):
            super()._inverse_phone()
