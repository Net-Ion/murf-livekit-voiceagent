import os
import sys
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "src"))
from mudra_service import check_mudra_eligibility, get_document_checklist

def test_shishu_category():
    res = check_mudra_eligibility(
        age=25,
        has_business=True,
        business_type="Tailoring Shop",
        annual_income_band="1-2 Lakhs",
        needs_loan_amount=40000,
    )
    assert res["eligibility_status"] == "Eligible"
    assert res["max_suggested_category"] == "Shishu"
    assert res["recommended_scheme"] == "Pradhan Mantri Mudra Yojana (PMMY)"
    assert len(res["document_checklist"]) > 0

def test_kishor_category():
    res = check_mudra_eligibility(
        age=30,
        has_business=True,
        business_type="Grocery Store",
        annual_income_band="3-5 Lakhs",
        needs_loan_amount=250000,
    )
    assert res["eligibility_status"] == "Eligible"
    assert res["max_suggested_category"] == "Kishor"

def test_tarun_category():
    res = check_mudra_eligibility(
        age=40,
        has_business=True,
        business_type="Auto Workshop",
        annual_income_band="5-10 Lakhs",
        needs_loan_amount=800000,
    )
    assert res["eligibility_status"] == "Eligible"
    assert res["max_suggested_category"] == "Tarun"

def test_over_ten_lakhs_not_covered():
    res = check_mudra_eligibility(
        age=35,
        has_business=True,
        business_type="Textile Factory",
        annual_income_band="15 Lakhs",
        needs_loan_amount=1500000,
    )
    assert res["eligibility_status"] == "Ineligible"
    assert res["max_suggested_category"] == "Not Covered under Mudra"

def test_underage_ineligible():
    res = check_mudra_eligibility(
        age=16,
        has_business=True,
        business_type="Repairing",
        annual_income_band="1 Lakh",
        needs_loan_amount=30000,
    )
    assert res["eligibility_status"] == "Ineligible"
    assert "at least 18 years" in res["reason"]

def test_no_business_ineligible():
    res = check_mudra_eligibility(
        age=28,
        has_business=False,
        business_type="",
        annual_income_band="",
        needs_loan_amount=50000,
    )
    assert res["eligibility_status"] == "Ineligible"

def test_get_document_checklist():
    shishu_docs = get_document_checklist("Shishu")
    assert shishu_docs["category"] == "Shishu"
    assert len(shishu_docs["document_checklist"]) > 3

    tarun_docs = get_document_checklist("Tarun")
    assert tarun_docs["category"] == "Tarun"
    assert "Audited Financial Statements" in str(tarun_docs["document_checklist"])
