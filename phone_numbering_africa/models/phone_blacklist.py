from odoo import api, models

from ..tools.numbering_plan import convert


class PhoneBlacklist(models.Model):
    _inherit = "phone.blacklist"

    @api.model
    def _convert_old_numbers(self):
        """Move the old Ivorian and Beninese numbers of the blacklist to the current plans."""
        blacklist = self.with_context(active_test=False)
        for entry in blacklist.search([]):
            new_number = convert(entry.number)
            if not new_number:
                continue
            existing = blacklist.search([("number", "=", new_number)])
            if not existing:
                entry.number = new_number
            elif entry.active:
                # An opt-out recorded under either number stays an opt-out.
                existing.active = True
                entry.active = False
