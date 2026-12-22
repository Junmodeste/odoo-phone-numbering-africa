"""Old 8-digit national numbers and the prefix the current plan adds in front.

Côte d'Ivoire (31 January 2021): ITU operational notice, annex 2,
https://www.itu.int/dms_pub/itu-t/oth/02/02/T02020000310006PDFE.pdf
Benin (30 November 2024): "01" in front of every fixed and mobile number.

Numbers whose leading digits are not listed (value-added services, unassigned
ranges) kept their format or never existed: they are never converted.
"""
import re

import phonenumbers

OLD_LENGTH = 8


def _by_leading_digits(ranges):
    return {digits: prefix for prefix, leading in ranges.items() for digits in leading.split()}


NEW_PREFIXES = {
    # Côte d'Ivoire: the prefix depends on the operator that held the range.
    225: _by_leading_digits({
        "01": "01 02 03 40 41 42 43 50 51 52 53 70 71 72 73",
        "05": "04 05 06 44 45 46 54 55 56 64 65 66 74 75 76 84 85 86 94 95 96",
        "07": "07 08 09 47 48 49 57 58 59 67 68 69 77 78 79 87 88 89 97 98",
        "21": "208 218 228 238",
        "25": "200 210 220 230 240 300 310 320 330 340 350 360",
        "27": "202 203 212 213 215 217 224 225 234 235 243 244 245 306 316 319 327 337 347 357 367",
    }),
    # Benin: 8x numbers (value-added services) are not part of the change.
    229: _by_leading_digits({"01": "2 4 5 6 9"}),
}


def convert_national(calling_code, national):
    """Return the 10-digit form of an old national number, or None."""
    if len(national) != OLD_LENGTH:
        return None
    plan = NEW_PREFIXES.get(calling_code, {})
    for length in (3, 2, 1):
        if prefix := plan.get(national[:length]):
            return prefix + national
    return None


def parse(number, region=None):
    """Parse one phone number as typed, without the changes Odoo makes on formatting.

    Return None when the text is not a single plain number (letters, extension).
    """
    if re.search(r"[^\W\d_]", number):
        return None
    try:
        # "00" is the international prefix, unreadable by the library without a region.
        parsed = phonenumbers.parse(re.sub(r"^\s*00", "+", number), region)
    except phonenumbers.NumberParseException:
        return None
    return None if parsed.extension else parsed


def convert(number, region=None):
    """Return the E.164 number of the current plan for an old number, or None."""
    parsed = parse(number, region)
    if not parsed:
        return None
    national = convert_national(parsed.country_code, phonenumbers.national_significant_number(parsed))
    return national and f"+{parsed.country_code}{national}"
