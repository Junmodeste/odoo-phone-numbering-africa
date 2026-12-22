from odoo import fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    # Odoo 18 only tracks "phone": keep the old mobile number in the chatter too.
    mobile = fields.Char(tracking=2)
