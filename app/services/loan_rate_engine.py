"""
Dynamic Loan Rate Engine
Real-time rate calculation based on market conditions and customer profile
"""

from datetime import datetime
from typing import Dict, List

class LoanRateEngine:
    def __init__(self):
        self.base_rates = {
            'PERSONAL_LOAN': 10.5,
            'HOME_LOAN': 8.5,
            'CAR_LOAN': 9.0,
            'BUSINESS_LOAN': 12.0,
            'GOLD_LOAN': 7.5
        }
        
        # Market factors that affect rates
        self.market_factors = {
            'repo_rate': 6.5,  # RBI repo rate
            'inflation': 4.2,
            'liquidity_ratio': 0.85,
            'competition_index': 0.7
        }
    
    def get_personalized_rate(self, customer_profile: Dict, loan_type: str, loan_amount: float) -> Dict:
        """Calculate personalized interest rate"""
        
        base_rate = self.base_rates.get(loan_type, 12.0)
        
        # Customer risk adjustment
        risk_adjustment = self._calculate_risk_adjustment(customer_profile)
        
        # Market condition adjustment
        market_adjustment = 0.2  # Simplified
        
        # Loan amount adjustment
        amount_adjustment = -0.1 if loan_amount > 500000 else 0
        
        # Relationship adjustment
        relationship_adjustment = 0.25 if customer_profile.get('segment') == 'PRIME' else 0
        
        # Final rate calculation
        final_rate = base_rate + risk_adjustment + market_adjustment + amount_adjustment - relationship_adjustment
        
        # Ensure rate is within reasonable bounds
        final_rate = max(6.0, min(24.0, final_rate))
        
        return {
            'loan_type': loan_type,
            'base_rate': base_rate,
            'final_rate': round(final_rate, 2),
            'adjustments': {
                'risk_adjustment': risk_adjustment,
                'market_adjustment': market_adjustment,
                'amount_adjustment': amount_adjustment,
                'relationship_discount': relationship_adjustment
            },
            'rate_valid_until': self._get_rate_validity(),
            'special_offers': []
        }
    
    def _calculate_risk_adjustment(self, customer_profile: Dict) -> float:
        """Calculate risk-based rate adjustment"""
        adjustment = 0.0
        
        # Credit score impact
        credit_score = customer_profile.get('credit_score', 650)
        if credit_score >= 800:
            adjustment -= 1.0  # Premium customers get discount
        elif credit_score >= 750:
            adjustment -= 0.5
        elif credit_score < 650:
            adjustment += 2.0  # Higher risk, higher rate
        elif credit_score < 600:
            adjustment += 3.5
        
        return adjustment
    
    def _get_rate_validity(self) -> str:
        """Get rate validity period"""
        from datetime import timedelta
        validity = datetime.now() + timedelta(days=7)  # 7 days validity
        return validity.strftime('%Y-%m-%d')

# Global rate engine instance
rate_engine = LoanRateEngine()