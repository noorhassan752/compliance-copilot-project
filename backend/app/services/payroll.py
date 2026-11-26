"""
Kenyan monthly payroll estimate (resident employee), rates verified 26 Nov 2026.

Order of calculation (KRA guidance since the Tax Laws (Amendment) Act 2024):
  1. NSSF employee  = 6% of pensionable pay, capped at the Upper Earnings Limit
  2. SHIF           = 2.75% of gross, minimum KSh 300
  3. Housing Levy   = 1.5% of gross (employer matches)
  4. Taxable pay    = gross - NSSF - SHIF - Housing Levy
  5. PAYE           = tax on bands - personal relief (never below zero)
  6. Net pay        = gross - NSSF - SHIF - Housing Levy - PAYE

Update RATES when the law changes - every figure lives here.
"""
from dataclasses import dataclass

RATES = {
    "as_of": "2026-11-26",
    "paye_bands": [  # (band width in KSh, rate) - monthly, Finance Act 2023 (unchanged by Finance Act 2026)
        (24_000, 0.10),
        (8_333, 0.25),
        (467_667, 0.30),
        (300_000, 0.325),
        (None, 0.35),
    ],
    "personal_relief": 2_400,
    "nssf_rate": 0.06,
    "nssf_lel": 9_000,  # Year 4, from 1 Feb 2026
    "nssf_uel": 108_000,
    "shif_rate": 0.0275,
    "shif_minimum": 300,
    "housing_levy_rate": 0.015,
    "remittance_day": 9,
}

SOURCES = [
    {"title": "KRA - PAYE bands and personal relief", "url": "https://www.kra.go.ke/en/individual/filing-paying/types-of-taxes/paye"},
    {"title": "NSSF - Year 4 (2026) contribution rates", "url": "https://www.nssf.or.ke/notice-to-employers-year-4-2026-nssf-contribution-rates"},
    {"title": "PwC Tax Summaries - SHIF", "url": "https://taxsummaries.pwc.com/Kenya/Individual/Other-taxes"},
    {"title": "KRA PAYE Brochure 2026 - Housing Levy deductibility", "url": "https://www.kra.go.ke/images/publications/PAYE-Brochure-2026.pdf"},
]


def _r(x: float) -> float:
    return round(x + 1e-9, 2)


def paye_on(taxable: float) -> float:
    tax, remaining = 0.0, max(taxable, 0.0)
    for width, rate in RATES["paye_bands"]:
        portion = remaining if width is None else min(remaining, width)
        tax += portion * rate
        remaining -= portion
        if remaining <= 0:
            break
    return tax


@dataclass
class Payslip:
    gross: float
    nssf_employee: float
    nssf_tier1: float
    nssf_tier2: float
    shif: float
    housing_levy: float
    taxable_pay: float
    tax_before_relief: float
    personal_relief: float
    paye: float
    total_deductions: float
    net_pay: float
    nssf_employer: float
    housing_levy_employer: float
    employer_total_cost: float

    def as_dict(self) -> dict:
        return {k: _r(v) for k, v in self.__dict__.items()}


def calculate(gross: float) -> Payslip:
    if gross < 0:
        raise ValueError("Gross pay cannot be negative.")
    r = RATES
    pensionable = min(gross, r["nssf_uel"])
    tier1 = min(pensionable, r["nssf_lel"]) * r["nssf_rate"]
    tier2 = max(pensionable - r["nssf_lel"], 0) * r["nssf_rate"]
    nssf = tier1 + tier2
    shif = max(gross * r["shif_rate"], r["shif_minimum"]) if gross > 0 else 0.0
    levy = gross * r["housing_levy_rate"]
    taxable = max(gross - nssf - shif - levy, 0.0)
    tax = paye_on(taxable)
    relief = min(r["personal_relief"], tax)
    paye = tax - relief
    deductions = nssf + shif + levy + paye
    return Payslip(
        gross=gross, nssf_employee=nssf, nssf_tier1=tier1, nssf_tier2=tier2, shif=shif, housing_levy=levy,
        taxable_pay=taxable, tax_before_relief=tax, personal_relief=relief, paye=paye,
        total_deductions=deductions, net_pay=gross - deductions, nssf_employer=nssf,
        housing_levy_employer=levy, employer_total_cost=gross + nssf + levy,
    )
