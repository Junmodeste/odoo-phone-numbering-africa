{
    "name": "Phone Numbering Africa (Côte d'Ivoire, Benin)",
    "version": "18.0.1.1.0",
    "summary": "Move old 8-digit Ivorian and Beninese phone numbers to the current 10-digit plans",
    "category": "Tools",
    "author": "Koffi Modeste Junior",
    "website": "https://github.com/Junmodeste/odoo-phone-numbering-africa",
    "license": "LGPL-3",
    "depends": ["contacts", "phone_validation"],
    "external_dependencies": {"python": ["phonenumbers"]},
    "data": [
        "security/ir.model.access.csv",
        "wizard/phone_numbering_wizard_views.xml",
    ],
    "post_init_hook": "post_init_hook",
    "installable": True,
}
