"""Local Rule-Based Financial Scheme Engine for Pradhan Mantri Mudra Yojana (PMMY).

Evaluates user eligibility for Mudra loan categories:
- Shishu: up to Rs 50,000
- Kishor: Rs 50,001 to Rs 5,00,000
- Tarun: Rs 5,00,001 to Rs 10,00,000
- Above Rs 10,00,000: Not covered under Mudra (exceeds Rs 10 Lakh limit)
"""

from datetime import datetime, timezone
import logging
from typing import Dict, Any, List

logger = logging.getLogger("mudra_service")

DOCUMENT_CHECKLISTS: Dict[str, List[str]] = {
    "Shishu": [
        "Aadhaar Card / Voter ID (Proof of Identity)",
        "PAN Card (or Form 60)",
        "Proof of Residence (Utility Bill / Ration Card)",
        "2 Recent Passport Size Photographs of Applicant",
        "Quotation / Invoice for Machinery, Equipment, or Stock to be purchased",
        "Proof of Business Name / Shop Location (if available)",
    ],
    "Kishor": [
        "Aadhaar Card & PAN Card of Applicant / Partners",
        "Proof of Residence & Business Address Proof",
        "Proof of Business Registration (GST / Shop & Establishment License / Udyam Registration)",
        "Bank Account Statement for the last 6 months",
        "2 Passport Size Photographs of Applicant",
        "Estimated Balance Sheet / Profit & Loss Statement for proposed expansion",
        "Quotation of Machinery / Inventory to be purchased",
    ],
    "Tarun": [
        "Aadhaar Card & PAN Card of Applicant / Promoters",
        "Proof of Business Address & Udyam / GST Registration",
        "Audited Financial Statements (Balance Sheet & P&L) for the last 2 years",
        "Income Tax Returns (ITR) for the last 2 years",
        "Bank Account Statement for the last 12 months",
        "Detailed Business Project Report outlining cash flows & expansion plan",
        "Sales Tax / GST Returns filed for the current financial year",
    ],
    "General": [
        "Aadhaar Card & PAN Card",
        "Proof of Business Address",
        "Bank Account Statement (6-12 months)",
        "Passport size photographs",
    ],
}


def get_document_checklist(category: str = "Shishu") -> Dict[str, Any]:
    """Return document checklist for a specific Mudra loan category."""
    cat_key = category.strip().capitalize()
    if cat_key not in DOCUMENT_CHECKLISTS:
        if "shishu" in category.lower():
            cat_key = "Shishu"
        elif "kishor" in category.lower():
            cat_key = "Kishor"
        elif "tarun" in category.lower():
            cat_key = "Tarun"
        else:
            cat_key = "General"

    return {
        "category": cat_key,
        "recommended_scheme": "Pradhan Mantri Mudra Yojana (PMMY)",
        "document_checklist": DOCUMENT_CHECKLISTS.get(cat_key, DOCUMENT_CHECKLISTS["General"]),
        "data_source": "Local Mudra Rule Engine v1.0",
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }


def check_mudra_eligibility(
    age: int,
    has_business: Any,
    business_type: str = "",
    annual_income_band: str = "",
    needs_loan_amount: float = 0.0,
) -> Dict[str, Any]:
    """Rule-based eligibility checker for Pradhan Mantri Mudra Yojana.

    Args:
        age: Age of the applicant (must be >= 18).
        has_business: Whether applicant has an existing or proposed non-farm business (bool or str).
        business_type: Nature of business (e.g. tailoring, retail, repair shop).
        annual_income_band: Approximate income range.
        needs_loan_amount: Required loan amount in INR.

    Returns:
        Dict containing eligibility_status, recommended_scheme, max_suggested_category,
        document_checklist, data_source, and checked_at.
    """
    logger.info(
        f"Evaluating Mudra eligibility: age={age}, has_business={has_business}, "
        f"type='{business_type}', loan_amount={needs_loan_amount}"
    )

    checked_time = datetime.now(timezone.utc).isoformat()
    scheme_name = "Pradhan Mantri Mudra Yojana (PMMY)"
    data_source_name = "Local Mudra Rule Engine v1.0"

    # Standardize has_business input
    has_biz_bool = True
    if isinstance(has_business, bool):
        has_biz_bool = has_business
    elif isinstance(has_business, str):
        val = has_business.strip().lower()
        if val in ["no", "false", "n", "nahi", "नहीं"]:
            has_biz_bool = False

    # Check Rule 1: Age >= 18
    if age < 18:
        return {
            "eligibility_status": "Ineligible",
            "reason": "Applicant must be at least 18 years of age to apply for a Mudra loan.",
            "recommended_scheme": scheme_name,
            "max_suggested_category": "Ineligible (Underage)",
            "max_loan_limit": 0,
            "document_checklist": [],
            "data_source": data_source_name,
            "checked_at": checked_time,
        }

    # Check Rule 2: Non-farm business enterprise
    if not has_biz_bool:
        return {
            "eligibility_status": "Ineligible",
            "reason": "Mudra loans are strictly for micro/small non-farm income-generating enterprises (manufacturing, trading, services).",
            "recommended_scheme": scheme_name,
            "max_suggested_category": "Ineligible (No Business)",
            "max_loan_limit": 0,
            "document_checklist": [],
            "data_source": data_source_name,
            "checked_at": checked_time,
        }

    # Check Rule 3: Loan Amount Boundaries & Category Assignment
    amount = float(needs_loan_amount) if needs_loan_amount else 0.0

    if amount > 1000000:
        return {
            "eligibility_status": "Ineligible",
            "reason": "Requested loan amount exceeds the maximum PMMY limit of Rs 10 Lakhs. We recommend exploring MSME Commercial Bank Loans.",
            "recommended_scheme": "MSME Commercial Bank Loan",
            "max_suggested_category": "Not Covered under Mudra",
            "max_loan_limit": 1000000,
            "document_checklist": [
                "Detailed Project Report (DPR)",
                "Collateral Property Documents",
                "3 Years Audited Financials & ITR",
            ],
            "data_source": data_source_name,
            "checked_at": checked_time,
        }

    # Determine Category
    if amount <= 50000:
        category = "Shishu"
        max_limit = 50000
    elif amount <= 500000:
        category = "Kishor"
        max_limit = 500000
    else:
        category = "Tarun"
        max_limit = 1000000

    docs = DOCUMENT_CHECKLISTS.get(category, DOCUMENT_CHECKLISTS["General"])

    return {
        "eligibility_status": "Eligible",
        "reason": f"Applicant qualifies for Mudra loan under the {category} category up to Rs {max_limit:,.0f}.",
        "recommended_scheme": scheme_name,
        "max_suggested_category": category,
        "max_loan_limit": max_limit,
        "requested_amount": amount,
        "business_type": business_type or "Micro/Small Business",
        "document_checklist": docs,
        "data_source": data_source_name,
        "checked_at": checked_time,
    }
