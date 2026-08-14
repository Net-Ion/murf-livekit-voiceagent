"""Government Scheme Rule Engine & Comparison Service for Bharat Finance Saathi.

Provides rules and comparison logic for:
- PMEGP (Prime Minister's Employment Generation Programme)
- Stand-Up India
- CGTMSE (Credit Guarantee Fund Trust for Micro and Small Enterprises)
- PMMY (Pradhan Mantri Mudra Yojana - cross-referencing mudra_service)
- Side-by-side comparison and tailored scheme recommendation engine based on business type, age, category, loan amount, and location.
"""

from datetime import datetime, timezone
import logging
import re
from typing import Dict, Any, List, Optional

logger = logging.getLogger("scheme_service")

# --- SCHEME SCHEMAS & DATA ---

PMEGP_DATA = {
    "name": "Prime Minister's Employment Generation Programme (PMEGP)",
    "administering_agency": "KVIC (Khadi and Village Industries Commission) / MSME Ministry",
    "max_project_cost": {
        "manufacturing": 5000000,  # Rs 50 Lakhs
        "service": 2000000,         # Rs 20 Lakhs
    },
    "subsidy_rates": {
        "general_urban": 0.15,
        "general_rural": 0.25,
        "special_urban": 0.25,      # SC/ST/OBC/Women/Ex-servicemen/PH/NE Region
        "special_rural": 0.35,      # SC/ST/OBC/Women/Ex-servicemen/PH/NE Region
    },
    "min_age": 18,
    "min_education": "8th Pass for manufacturing projects > Rs 10L or service projects > Rs 5L",
    "collateral": "No collateral required for loans up to Rs 10 Lakhs (covered under CGTMSE).",
}

STANDUP_INDIA_DATA = {
    "name": "Stand-Up India Scheme",
    "administering_agency": "SIDBI / Ministry of Finance",
    "min_loan_amount": 1000000,     # Rs 10 Lakhs
    "max_loan_amount": 10000000,    # Rs 1 Crore
    "target_beneficiaries": [
        "Scheduled Caste (SC)",
        "Scheduled Tribe (ST)",
        "Women Entrepreneurs",
    ],
    "enterprise_type": "Greenfield enterprise in manufacturing, services, trading, or agriculture-allied activities",
    "non_individual_holding": "At least 51% of shareholding and controlling stake must be held by SC/ST or Woman entrepreneur",
    "repayment_period": "Up to 7 years with a moratorium period of up to 18 months",
}

CGTMSE_DATA = {
    "name": "Credit Guarantee Fund Trust for Micro and Small Enterprises (CGTMSE)",
    "administering_agency": "Ministry of MSME & SIDBI",
    "max_guarantee_cover": 50000000,  # Rs 5 Crore
    "guarantee_coverage_percentage": {
        "micro_up_to_5L": 0.85,
        "women_or_sc_st": 0.85,
        "general_mse": 0.75,
    },
    "key_benefit": "Enables Micro & Small Enterprises (MSEs) to obtain bank credit without third-party guarantee or collateral security.",
}


def is_special_category(category_str: str) -> bool:
    """Check if the applicant category belongs to PMEGP special tier."""
    if not category_str:
        return False
    cat = category_str.strip().lower()
    if cat == "general" or cat == "gen":
        return False
    special_patterns = [r"\bsc\b", r"\bst\b", r"\bobc\b", r"women", r"woman", r"ex-service", r"\bph\b", r"disab", r"north[ -]?east"]
    return any(re.search(pattern, cat) for pattern in special_patterns)


def get_pmegp_details(
    business_type: str = "manufacturing",
    project_cost: float = 0.0,
    category: str = "general",
    location_type: str = "urban",
) -> Dict[str, Any]:
    """Calculate PMEGP subsidy, loan eligibility, and requirements."""
    b_type = business_type.strip().lower()
    is_mfg = "manufactur" in b_type or "factory" in b_type or "unit" in b_type
    sector = "manufacturing" if is_mfg else "service"
    max_cost = PMEGP_DATA["max_project_cost"][sector]

    loc_clean = location_type.strip().lower()
    is_special = is_special_category(category)
    is_rural = "rural" in loc_clean or "gaon" in loc_clean or "village" in loc_clean

    if is_special and is_rural:
        rate_key = "special_rural"
    elif is_special:
        rate_key = "special_urban"
    elif is_rural:
        rate_key = "general_rural"
    else:
        rate_key = "general_urban"

    subsidy_rate = PMEGP_DATA["subsidy_rates"][rate_key]
    actual_cost = min(project_cost, max_cost) if project_cost > 0 else max_cost
    estimated_subsidy = actual_cost * subsidy_rate

    return {
        "scheme": PMEGP_DATA["name"],
        "sector": sector.capitalize(),
        "max_eligible_project_cost": max_cost,
        "applied_project_cost": actual_cost,
        "location": "Rural" if is_rural else "Urban",
        "category_tier": "Special Category" if is_special else "General Category",
        "subsidy_percentage": f"{int(subsidy_rate * 100)}%",
        "estimated_subsidy_amount": estimated_subsidy,
        "own_contribution": "5% (Special)" if is_special else "10% (General)",
        "education_qualification": PMEGP_DATA["min_education"],
        "collateral": PMEGP_DATA["collateral"],
        "data_source": "Local Government Scheme Rule Engine v1.0",
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }


def get_standup_india_details(
    category: str = "",
    loan_amount: float = 0.0,
    is_greenfield: bool = True,
) -> Dict[str, Any]:
    """Evaluate eligibility for Stand-Up India scheme."""
    is_eligible_category = is_special_category(category)

    amount = float(loan_amount) if loan_amount else 2500000.0
    amount_in_range = 1000000 <= amount <= 10000000

    if is_eligible_category and amount_in_range and is_greenfield:
        status = "Eligible"
        reason = "Applicant is an SC/ST or Woman entrepreneur setting up a new (greenfield) enterprise within the Rs 10L - Rs 1Cr range."
    elif not is_eligible_category:
        status = "Ineligible"
        reason = "Stand-Up India is strictly for SC, ST, or Woman entrepreneurs. For general applicants, consider PMEGP or MUDRA."
    elif not amount_in_range:
        status = "Ineligible"
        reason = f"Requested loan amount (Rs {amount:,.0f}) is outside the Stand-Up India limit of Rs 10 Lakhs to Rs 1 Crore."
    else:
        status = "Ineligible"
        reason = "Stand-Up India requires setting up a new (greenfield) enterprise."

    return {
        "scheme": STANDUP_INDIA_DATA["name"],
        "eligibility_status": status,
        "reason": reason,
        "min_loan_limit": STANDUP_INDIA_DATA["min_loan_amount"],
        "max_loan_limit": STANDUP_INDIA_DATA["max_loan_amount"],
        "requested_amount": amount,
        "target_beneficiaries": ", ".join(STANDUP_INDIA_DATA["target_beneficiaries"]),
        "repayment_period": STANDUP_INDIA_DATA["repayment_period"],
        "data_source": "Local Government Scheme Rule Engine v1.0",
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }


def get_cgtmse_details(
    loan_amount: float = 0.0,
    category: str = "",
) -> Dict[str, Any]:
    """Retrieve CGTMSE guarantee terms and limits."""
    amount = float(loan_amount) if loan_amount else 1000000.0
    is_women_sc_st = is_special_category(category)

    if amount <= 500000 or is_women_sc_st:
        coverage = "85%"
    else:
        coverage = "75% to 80%"

    return {
        "scheme": CGTMSE_DATA["name"],
        "max_guarantee_limit": CGTMSE_DATA["max_guarantee_cover"],
        "requested_amount": amount,
        "guarantee_coverage": coverage,
        "key_benefit": CGTMSE_DATA["key_benefit"],
        "collateral_required": False,
        "data_source": "Local Government Scheme Rule Engine v1.0",
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }


def compare_government_schemes(
    business_type: str = "Manufacturing",
    loan_amount: float = 500000.0,
    category: str = "General",
    age: int = 25,
    location_type: str = "urban",
) -> Dict[str, Any]:
    """Perform comprehensive side-by-side comparison of major Indian government business schemes
    (PMEGP, Stand-Up India, CGTMSE, MUDRA) and recommend the optimal choice based on user profile.
    """
    amount = float(loan_amount) if loan_amount > 0 else 500000.0
    b_type = business_type or "Manufacturing"
    is_special = is_special_category(category)
    is_mfg = "manufactur" in b_type.lower() or "factory" in b_type.lower()

    # Calculate individual scheme snapshots
    pmegp = get_pmegp_details(business_type=b_type, project_cost=amount, category=category, location_type=location_type)
    standup = get_standup_india_details(category=category, loan_amount=amount, is_greenfield=True)
    cgtmse = get_cgtmse_details(loan_amount=amount, category=category)

    # Determine recommended scheme
    if age < 18:
        best_scheme = "Ineligible due to age"
        recommendation_reason = "Applicant must be at least 18 years old for government business loan schemes."
    elif amount > 10000000:
        best_scheme = "CGTMSE Collateral-Free Bank Credit"
        recommendation_reason = f"For loan requirements exceeding Rs 1 Crore (up to Rs 5 Crore), CGTMSE collateral-free guarantee cover is the most suitable option."
    elif is_special and amount >= 1000000:
        best_scheme = "Stand-Up India Scheme"
        recommendation_reason = f"For SC/ST or Women entrepreneurs requiring loans between Rs 10 Lakhs and Rs 1 Crore, Stand-Up India offers dedicated bank credit with up to 7-year repayment and low interest."
    elif is_mfg and amount <= 5000000:
        best_scheme = "PMEGP (Prime Minister's Employment Generation Programme)"
        recommendation_reason = f"For a manufacturing project of Rs {amount:,.0f}, PMEGP offers a lucrative capital subsidy of {pmegp['subsidy_percentage']} (approx. Rs {pmegp['estimated_subsidy_amount']:,.0f})."
    elif amount <= 1000000:
        best_scheme = "Pradhan Mantri Mudra Yojana (PMMY)"
        cat_name = "Shishu" if amount <= 50000 else ("Kishor" if amount <= 500000 else "Tarun")
        recommendation_reason = f"For non-farm business loans up to Rs 10 Lakhs without subsidy requirement, Mudra ({cat_name} category) provides simple processing and zero collateral."
    else:
        best_scheme = "PMEGP or CGTMSE Covered Commercial Bank Loan"
        recommendation_reason = "Suitable for medium scale business expansion with partial subsidy or collateral-free guarantee."

    return {
        "comparison_matrix": {
            "MUDRA (PMMY)": {
                "max_limit": "Rs 10 Lakhs",
                "subsidy": "No subsidy (Direct loan)",
                "collateral": "Zero collateral",
                "best_for": "Micro enterprises requiring quick working capital up to Rs 10L",
            },
            "PMEGP": {
                "max_limit": "Rs 50 Lakhs (Manufacturing) / Rs 20 Lakhs (Service)",
                "subsidy": f"{pmegp['subsidy_percentage']} ({pmegp['location']}, {pmegp['category_tier']})",
                "collateral": "Collateral-free up to Rs 10 Lakhs (CGTMSE)",
                "best_for": "New manufacturing/service setups seeking heavy government capital subsidy",
            },
            "Stand-Up India": {
                "max_limit": "Rs 10 Lakhs to Rs 1 Crore",
                "subsidy": "Interest subsidy & margin money support",
                "collateral": "CGTMSE guarantee or collateral",
                "best_for": "SC/ST and Woman entrepreneurs setting up greenfield projects",
            },
            "CGTMSE": {
                "max_limit": "Rs 5 Crore",
                "subsidy": "Credit guarantee cover (75%-85%)",
                "collateral": "No third-party collateral required",
                "best_for": "Micro & Small Enterprises needing high credit limits without collateral",
            },
        },
        "recommended_scheme": best_scheme,
        "recommendation_reason": recommendation_reason,
        "user_summary": {
            "business_type": b_type,
            "requested_loan_amount": amount,
            "category": category,
            "age": age,
            "location_type": location_type,
        },
        "data_source": "Local Government Scheme Rule Engine v1.0",
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }
