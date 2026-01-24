import pytest
from app.services.underwriting_engine import run_common_underwriting
from app.models.lending_models import PersonalLoanApplication
from app.models.common_models import ApplicantProfile, BureauProfile
from app.services.income_evaluator import evaluate_income
from app.services.fraud_checker import check_fraud

def test_approve_good_profile():
    applicant = ApplicantProfile(
        customer_id="CUST001",
        name="Test User",
        age=32,
        segment="SALARIED",
        monthly_income=75000,
        existing_emi=5000,
        employment_type="salaried",
        job_tenure_months=48,
        salary_stable=True,
        balance_trend="stable"
    )
    
    bureau = BureauProfile(
        customer_id="CUST001",
        credit_score=760,
        dpd_months=0,
        bounce_count=0,
        recent_delinquency=False,
        pre_approved_limit=500000
    )
    
    app = PersonalLoanApplication(
        amount=300000,
        tenure_months=36,
        applicant=applicant,
        bureau=bureau
    )
    
    income_eval = evaluate_income(app)
    fraud_eval = check_fraud({"declared_income": 75000, "bank_avg_credits": 75000})
    
    decision = run_common_underwriting(app, 12.0, income_eval, fraud_eval)
    
    assert decision.decision in ["APPROVE", "CONDITIONAL"]
    assert decision.foir < 50

def test_reject_low_score():
    applicant = ApplicantProfile(
        customer_id="CUST999",
        name="Test User",
        age=30,
        segment="SALARIED",
        monthly_income=50000,
        existing_emi=0,
        employment_type="salaried",
        job_tenure_months=24,
        salary_stable=True,
        balance_trend="stable"
    )
    
    bureau = BureauProfile(
        customer_id="CUST999",
        credit_score=650,
        dpd_months=0,
        bounce_count=0,
        recent_delinquency=False,
        pre_approved_limit=0
    )
    
    app = PersonalLoanApplication(
        amount=300000,
        tenure_months=36,
        applicant=applicant,
        bureau=bureau
    )
    
    income_eval = evaluate_income(app)
    fraud_eval = check_fraud({"declared_income": 50000, "bank_avg_credits": 50000})
    
    decision = run_common_underwriting(app, 12.0, income_eval, fraud_eval)
    
    assert decision.decision == "REJECT"
    assert "LOW_SCORE" in decision.reason_codes

def test_reject_high_dpd():
    applicant = ApplicantProfile(
        customer_id="CUST998",
        name="Test User",
        age=35,
        segment="SALARIED",
        monthly_income=60000,
        existing_emi=5000,
        employment_type="salaried",
        job_tenure_months=36,
        salary_stable=True,
        balance_trend="stable"
    )
    
    bureau = BureauProfile(
        customer_id="CUST998",
        credit_score=750,
        dpd_months=3,
        bounce_count=0,
        recent_delinquency=True,
        pre_approved_limit=0
    )
    
    app = PersonalLoanApplication(
        amount=200000,
        tenure_months=24,
        applicant=applicant,
        bureau=bureau
    )
    
    income_eval = evaluate_income(app)
    fraud_eval = check_fraud({"declared_income": 60000, "bank_avg_credits": 60000})
    
    decision = run_common_underwriting(app, 12.0, income_eval, fraud_eval)
    
    assert decision.decision == "REJECT"
    assert "HIGH_DPD" in decision.reason_codes
