import math

def calculate_emi(principal: float, annual_rate: float, tenure_months: int) -> float:
    if annual_rate == 0:
        return principal / tenure_months
    r = annual_rate / (12 * 100)
    emi = principal * r * math.pow(1 + r, tenure_months) / (math.pow(1 + r, tenure_months) - 1)
    return round(emi, 2)

def generate_schedule(principal: float, annual_rate: float, tenure_months: int) -> list[dict]:
    schedule = []
    balance = principal
    r = annual_rate / (12 * 100)
    emi = calculate_emi(principal, annual_rate, tenure_months)
    
    for month in range(1, tenure_months + 1):
        interest = balance * r
        principal_paid = emi - interest
        balance -= principal_paid
        balance = max(0, balance)
        
        schedule.append({
            "month": month,
            "emi": round(emi, 2),
            "interest": round(interest, 2),
            "principal": round(principal_paid, 2),
            "balance": round(balance, 2)
        })
    
    return schedule
