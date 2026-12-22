# Benin number patterns taken from the libphonenumber project (Apache License 2.0):
# https://github.com/daviddrysdale/python-phonenumbers/blob/v9.0.46/python/phonenumbers/data/region_BJ.py
"""Teach the phonenumbers library the current plan of Benin.

The version shipped with Odoo predates the change of November 2024: it refuses
every current number. As in phone_validation, the library is patched for the
whole Odoo process.
"""
from phonenumbers.phonemetadata import NumberFormat, PhoneMetadata, PhoneNumberDesc


def patch_benin():
    metadata = PhoneMetadata.metadata_for_region("BJ")
    if 10 not in metadata.general_desc.possible_length:
        # A region can only be declared once.
        del PhoneMetadata._region_metadata["BJ"]
        metadata = PhoneMetadata(
            id="BJ",
            country_code=229,
            international_prefix="00",
            general_desc=PhoneNumberDesc(national_number_pattern=r"01\d{8}", possible_length=(10,)),
            fixed_line=PhoneNumberDesc(
                national_number_pattern=r"012\d{7}", example_number="0120211234", possible_length=(10,)
            ),
            mobile=PhoneNumberDesc(
                national_number_pattern=r"01(?:2[5-9]|[4-69]\d)\d{6}",
                example_number="0195123456",
                possible_length=(10,),
            ),
            number_format=[
                NumberFormat(
                    pattern=r"(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})",
                    format=r"\1 \2 \3 \4 \5",
                    leading_digits_pattern=["0"],
                )
            ],
            mobile_number_portable_region=True,
        )
    # Old numbers get their prefix on formatting, as Odoo 18+ does for Ivorian mobiles.
    metadata.number_format.append(
        NumberFormat(
            pattern=r"(\d{2})(\d{2})(\d{2})(\d{2})",
            format=r"01 \1 \2 \3 \4",
            leading_digits_pattern=["[24-69]"],
        )
    )


patch_benin()
