from app.models.lending_models import BaseLoanApplication, BusinessLoanApplication

class IncomeEvaluation:
    def __init__(self):
        self.flags = []
        self.effective_income = 0.0
        self.is_stable = True

def evaluate_income(app: BaseLoanApplication) -> IncomeEvaluation:
    result = IncomeEvaluation()
    result.effective_income = app.applicant.monthly_income
    
    if app.applicant.employment_type == "salaried":
        if app.applicant.job_tenure_months < 6:
            result.flags.append("LOW_JOB_TENURE")
            result.is_stable = False
        
        if not app.applicant.salary_stable or app.applicant.balance_trend == "declining":
            result.flags.append("UNSTABLE_SALARY_BEHAVIOUR")
            result.is_stable = False
    
    elif app.applicant.employment_type == "self_employed":
        if isinstance(app, BusinessLoanApplication):
            result.effective_income = max(0.7 * app.avg_monthly_turnover, app.applicant.monthly_income)
            
            if app.business_vintage_months < 12:
                result.flags.append("NEW_BUSINESS")
                result.is_stable = False
            
            if app.cash_heavy_business:
                result.flags.append("CASH_HEAVY_BUSINESS")
                result.is_stable = False
        
        if app.applicant.balance_trend in ["volatile", "declining"]:
            result.flags.append("HIGH_INCOME_VARIABILITY")
            result.is_stable = False
    
    return result
