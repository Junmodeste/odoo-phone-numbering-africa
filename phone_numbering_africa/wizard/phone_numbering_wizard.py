import phonenumbers

from odoo import api, fields, models

from ..tools.numbering_plan import NEW_PREFIXES, OLD_LENGTH, convert, parse


class PhoneNumberingWizard(models.TransientModel):
    _name = "phone.numbering.wizard"
    _description = "Convert Old Phone Numbers"

    country_id = fields.Many2one(
        "res.country",
        string="Default Country",
        domain=[("phone_code", "in", list(NEW_PREFIXES))],
        help="Country of the numbers typed without +225 or +229 when no country is known. Leave empty to skip them.",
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
        """List the old numbers, without changing anything on their records."""
        self.ensure_one()
        self.line_ids.unlink()
        self.env["phone.numbering.wizard.line"].create(self._prepare_line_values())
        self.analyzed = True
        return self._reopen()

    def action_convert(self):
        """Write the new numbers on the records; lines without a new number are left alone."""
        self.ensure_one()
        converted = 0
        for line in self.line_ids.filtered("new_number"):
            record = line.record.exists()
            # The record may have been edited or deleted since the analysis.
            if not record:
                continue
            if record[line.field_name] == line.old_number:
                record[line.field_name] = line.new_number
            # Also count a number that Odoo synchronized from a record converted before.
            converted += record[line.field_name] == line.new_number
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

    @api.model
    def _get_model_names(self):
        """Models whose phone numbers are converted, in the order of the conversion."""
        return ["res.partner"]

    def _get_country(self, record):
        """The country known for the record, or an empty recordset."""
        return record.country_id or record.commercial_partner_id.country_id

    def _prepare_line_values(self):
        return [values for name in self._get_model_names() for values in self._prepare_model_line_values(name)]

    def _prepare_model_line_values(self, model_name):
        Model = self.env[model_name].with_context(active_test=False)
        fnames = Model._phone_get_number_fields()
        domain = ["|"] * (len(fnames) - 1) + [(fname, "!=", False) for fname in fnames]
        values = []
        for record in Model.search(domain):
            country = self._get_country(record) or self.country_id
            for fname in fnames:
                number = record[fname]
                if not number:
                    continue
                new_number = convert(number, country.code or None)
                if new_number:
                    # Empty when Odoo refuses the result: the line is then left for review.
                    new_number = record._phone_format(number=new_number, force_format="INTERNATIONAL")
                elif not self._needs_review(record, number, country):
                    continue
                values.append({
                    "wizard_id": self.id,
                    "record": f"{model_name},{record.id}",
                    "field_name": fname,
                    "old_number": number,
                    "new_number": new_number,
                })
        return values

    def _needs_review(self, record, number, country):
        """Whether an Ivorian or Beninese number is neither convertible nor valid."""
        parsed = parse(number, country.code or None)
        calling_code = parsed.country_code if parsed else country.phone_code
        if calling_code not in NEW_PREFIXES:
            return False
        # An 8-digit number out of the conversion table, whatever Odoo makes of it.
        if parsed and len(phonenumbers.national_significant_number(parsed)) == OLD_LENGTH:
            return True
        return not record._phone_format(number=number, country=country)


class PhoneNumberingWizardLine(models.TransientModel):
    _name = "phone.numbering.wizard.line"
    _description = "Old Phone Number"
    _order = "new_number, id"

    wizard_id = fields.Many2one("phone.numbering.wizard", required=True, ondelete="cascade")
    record = fields.Reference(selection="_selection_record", string="Name", required=True, readonly=True)
    field_name = fields.Char(required=True, readonly=True)
    old_number = fields.Char(string="Current Number", required=True, readonly=True)
    new_number = fields.Char(readonly=True)

    @api.model
    def _selection_record(self):
        IrModel = self.env["ir.model"]
        return [(name, IrModel._get(name).name) for name in self.env["phone.numbering.wizard"]._get_model_names()]
