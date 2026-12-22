import phonenumbers

from odoo import api, fields, models

from ..tools.numbering_plan import NEW_PREFIXES, OLD_LENGTH, convert, parse


class PhoneNumberingWizard(models.TransientModel):
    _name = "phone.numbering.wizard"
    _description = "Convert Old Phone Numbers"

    country_id = fields.Many2one(
        "res.country",
        string="Country of contacts without one",
        domain=[("phone_code", "in", list(NEW_PREFIXES))],
        help="Leave empty to skip the numbers typed without +225 or +229 on contacts that have no country.",
    )
    analyzed = fields.Boolean()
    line_ids = fields.One2many("phone.numbering.wizard.line", "wizard_id", string="Numbers")
    ready_count = fields.Integer(compute="_compute_counts")
    review_count = fields.Integer(compute="_compute_counts")

    @api.depends("line_ids.new_number")
    def _compute_counts(self):
        for wizard in self:
            ready = wizard.line_ids.filtered("new_number")
            wizard.ready_count = len(ready)
            wizard.review_count = len(wizard.line_ids - ready)

    def action_analyze(self):
        """List the old numbers of the contacts, without changing anything on them."""
        self.ensure_one()
        self.line_ids.unlink()
        self.env["phone.numbering.wizard.line"].create(self._prepare_line_values())
        self.analyzed = True
        return self._reopen()

    def action_convert(self):
        """Write the new numbers on the contacts; lines without a new number are left alone."""
        self.ensure_one()
        converted = 0
        for line in self.line_ids.filtered("new_number"):
            partner = line.partner_id
            # The contact may have been edited since the analysis.
            if partner[line.field_name] == line.old_number:
                partner[line.field_name] = line.new_number
                converted += 1
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "type": "success",
                "message": self.env._("%s phone numbers converted.", converted),
                "next": {"type": "ir.actions.act_window_close"},
            },
        }

    def _reopen(self):
        action = self.env["ir.actions.act_window"]._for_xml_id("phone_numbering_africa.phone_numbering_wizard_action")
        return {**action, "res_id": self.id}

    def _prepare_line_values(self):
        Partner = self.env["res.partner"].with_context(active_test=False)
        fnames = Partner._phone_get_number_fields()
        domain = ["|"] * (len(fnames) - 1) + [(fname, "!=", False) for fname in fnames]
        values = []
        for partner in Partner.search(domain):
            country = partner.country_id or partner.commercial_partner_id.country_id or self.country_id
            for fname in fnames:
                number = partner[fname]
                if not number:
                    continue
                new_number = convert(number, country.code or None)
                if new_number:
                    # Empty when Odoo refuses the result: the line is then left for review.
                    new_number = partner._phone_format(number=new_number, force_format="INTERNATIONAL")
                elif not self._needs_review(partner, number, country):
                    continue
                values.append({
                    "wizard_id": self.id,
                    "partner_id": partner.id,
                    "field_name": fname,
                    "old_number": number,
                    "new_number": new_number,
                })
        return values

    def _needs_review(self, partner, number, country):
        """Whether an Ivorian or Beninese number is neither convertible nor valid."""
        parsed = parse(number, country.code or None)
        calling_code = parsed.country_code if parsed else country.phone_code
        if calling_code not in NEW_PREFIXES:
            return False
        # An 8-digit number out of the conversion table, whatever Odoo makes of it.
        if parsed and len(phonenumbers.national_significant_number(parsed)) == OLD_LENGTH:
            return True
        return not partner._phone_format(number=number, country=country)


class PhoneNumberingWizardLine(models.TransientModel):
    _name = "phone.numbering.wizard.line"
    _description = "Old Phone Number"
    _order = "new_number, id"

    wizard_id = fields.Many2one("phone.numbering.wizard", required=True, ondelete="cascade")
    partner_id = fields.Many2one("res.partner", string="Contact", required=True, readonly=True, ondelete="cascade")
    field_name = fields.Char(required=True, readonly=True)
    old_number = fields.Char(string="Current Number", required=True, readonly=True)
    new_number = fields.Char(readonly=True)
