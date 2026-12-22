from .tools.numbering_plan import NEW_PREFIXES


def post_init_hook(env):
    """Bring the numbers computed or stored by Odoo itself to the current plans.

    Without this, a blacklisted old number no longer matches its contact, who
    would receive SMS again.
    """
    env["phone.blacklist"]._convert_old_numbers()
    for model in env.values():
        field = model._fields.get("phone_sanitized")
        if model._abstract or not field or not field.store or not field.compute:
            continue
        records = model.with_context(active_test=False).search([
            "|",
            ("phone_sanitized", "=", False),
            *["|"] * (len(NEW_PREFIXES) - 1),
            *[("phone_sanitized", "=like", f"+{code}%") for code in NEW_PREFIXES],
        ])
        env.add_to_compute(field, records)
