"""Project-wide constants. Change values here, not inside notebooks."""
from __future__ import annotations

SNAPSHOT_DATE = "2026-11-01"
RAW_PATTERN = "BasicCompanyData-2026-11-01-part{n}_7.csv"
N_PARTS = 7

# Sampling
SAMPLE_SEED = "veridion-vat-2026"   # string seed for hash-based sampling
N_PER_STRATUM = 100

# Columns kept from the 55 Companies House columns (renamed to snake_case).
KEEP_COLUMNS = {
    "CompanyName": "company_name",
    "CompanyNumber": "company_number",
    "RegAddress.AddressLine1": "addr_line1",
    "RegAddress.AddressLine2": "addr_line2",
    "RegAddress.PostTown": "post_town",
    "RegAddress.County": "county",
    "RegAddress.Country": "country",
    "RegAddress.PostCode": "postcode",
    "CompanyCategory": "company_category",
    "CompanyStatus": "company_status",
    "CountryOfOrigin": "country_of_origin",
    "IncorporationDate": "incorporation_date",
    "Accounts.AccountCategory": "accounts_category",
    "Accounts.LastMadeUpDate": "accounts_last_made_up",
    "SICCode.SicText_1": "sic_1",
    "SICCode.SicText_2": "sic_2",
    "SICCode.SicText_3": "sic_3",
    "SICCode.SicText_4": "sic_4",
    **{f"PreviousName_{i}.CompanyName": f"previous_name_{i}" for i in range(1, 11)},
}
