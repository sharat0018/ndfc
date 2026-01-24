from datetime import datetime
from app.models.lending_models import BaseLoanApplication
from app.core.config_loader import ConfigLoader

class RiskEngine:
    def __init__(self):
        self.config = ConfigLoader()
        self.risk_rules = self.config.load("risk_rules")
    
    def calculate_risk_score(self, app: BaseLoanApplication, bureau_data: dict) -> dict:
        score = 0
        flags = []
        
        credit_score = bureau_data.get("credit_score", 0)
        if credit_score >= 750:
            credit_component = 40
        elif credit_score >= 700:
            credit_component = 30
        elif credit_score >= 650:
            credit_component = 20
        else:
            credit_component = 10
            flags.append("LOW_CREDIT_SCORE")
        
        stability_index = self.calculate_stability_index(app)
        income_component = stability_index * 0.3
        
        repayment_index = self.calculate_repayment_index(bureau_data)
        repayment_component = repayment_index * 0.2
        
        foir = (app.applicant.existing_emi / app.applicant.monthly_income) * 100
        if foir <= 30:
            foir_component = 10
        elif foir <= 40:
            foir_component = 7
        else:
            foir_component = 3
            flags.append("HIGH_FOIR")
        
        total_score = credit_component + income_component + repayment_component + foir_component
        
        return {
            "risk_score": round(total_score, 2),
            "risk_band": "LOW" if total_score >= 80 else "MEDIUM" if total_score >= 60 else "HIGH" if total_score >= 40 else "VERY_HIGH",
            "components": {"credit": credit_component, "stability": income_component, "repayment": repayment_component, "foir": foir_component},
            "flags": flags
        }
    
    def calculate_stability_index(self, app: BaseLoanApplication) -> float:
        score = 100
        
        if app.applicant.employment_type == "salaried":
            if app.applicant.job_tenure_months < 6:
                score -= 30
            elif app.applicant.job_tenure_months < 12:
                score -= 15
            if not app.applicant.salary_stable:
                score -= 20
            if app.applicant.balance_trend == "declining":
                score -= 25
            elif app.applicant.balance_trend == "volatile":
                score -= 15
        else:
            if app.applicant.job_tenure_months < 24:
                score -= 40
            if app.applicant.balance_trend != "stable":
                score -= 30
        
        return max(0, min(100, score))
    
    def calculate_repayment_index(self, bureau_data: dict) -> float:
        score = 100
        
        dpd_months = bureau_data.get("dpd_months", 0)
        bounce_count = bureau_data.get("bounce_count", 0)
        
        if dpd_months >= 2:
            score -= 50
        elif dpd_months == 1:
            score -= 25
        
        if bounce_count >= 2:
            score -= 40
        elif bounce_count == 1:
            score -= 20
        
        if bureau_data.get("recent_delinquency", False):
            score -= 30
        
        return max(0, min(100, score))
    
    def detect_anomalies(self, app: BaseLoanApplication, history: list) -> list:
        anomalies = []
        
        if len(history) > 0:
            avg_income = sum(h.get("income", 0) for h in history) / len(history)
            if app.applicant.monthly_income > avg_income * 1.5:
                anomalies.append("INCOME_SPIKE")
        
        recent_attempts = [h for h in history if (datetime.now() - datetime.fromisoformat(h.get("timestamp", datetime.now().isoformat()))).days <= 30]
        if len(recent_attempts) >= 3:
            anomalies.append("REPEATED_ATTEMPTS")
        
        if len(history) > 0 and app.amount > history[-1].get("amount", 0) * 2:
            anomalies.append("AMOUNT_ESCALATION")
        
        return anomalies
