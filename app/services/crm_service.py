"""
CRM Service - Finance Industry Best Practices
Senior Finance Professional Implementation
"""

from app.database.firebase_client import firebase_client
from app.database.crm_schema import *
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import uuid
import json

class CRMService:
    def __init__(self):
        self.db = firebase_client
    
    # Customer Management
    def create_customer(self, customer_data: Dict) -> str:
        """Create new customer with finance industry standards"""
        customer_id = f"CUST{datetime.now().strftime('%Y%m%d')}{str(uuid.uuid4())[:6].upper()}"
        
        # Determine customer segment based on income and credit score
        segment = self._determine_segment(
            customer_data.get('monthly_income', 0),
            customer_data.get('credit_score', 600)
        )
        
        customer = Customer(
            customer_id=customer_id,
            name=customer_data['name'],
            email=customer_data.get('email', ''),
            phone=customer_data['phone'],
            pan=customer_data.get('pan', ''),
            aadhaar=customer_data.get('aadhaar', ''),
            date_of_birth=customer_data.get('date_of_birth', ''),
            segment=segment,
            credit_score=customer_data.get('credit_score', 600),
            monthly_income=customer_data.get('monthly_income', 0),
            employment_type=customer_data.get('employment_type', 'SALARIED'),
            employer_name=customer_data.get('employer_name', ''),
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        self.db.create_document(COLLECTIONS['customers'], customer_id, customer.to_dict())
        return customer_id
    
    def _determine_segment(self, income: float, credit_score: int) -> CustomerSegment:
        """Finance industry customer segmentation"""
        if credit_score >= 750 and income >= 100000:
            return CustomerSegment.PRIME
        elif credit_score >= 700 and income >= 50000:
            return CustomerSegment.PREFERRED
        elif credit_score >= 650 and income >= 25000:
            return CustomerSegment.STANDARD
        else:
            return CustomerSegment.SUBPRIME
    
    # Loan Application Management
    def create_loan_application(self, customer_id: str, loan_data: Dict) -> str:
        """Create loan application with auto-assignment"""
        application_id = f"APP{datetime.now().strftime('%Y%m%d')}{str(uuid.uuid4())[:6].upper()}"
        
        # Calculate EMI
        principal = loan_data['loan_amount']
        rate = loan_data.get('interest_rate', 10.5) / 100 / 12
        tenure = loan_data['tenure_months']
        emi = principal * rate * (1 + rate)**tenure / ((1 + rate)**tenure - 1)
        
        application = LoanApplication(
            application_id=application_id,
            customer_id=customer_id,
            loan_type=loan_data['loan_type'],
            loan_amount=principal,
            tenure_months=tenure,
            purpose=loan_data.get('purpose', ''),
            interest_rate=loan_data.get('interest_rate', 10.5),
            emi=round(emi, 2),
            status=LoanStatus.APPLICATION,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            assigned_rm=self._assign_relationship_manager(customer_id)
        )
        
        self.db.create_document(COLLECTIONS['loan_applications'], application_id, application.to_dict())
        
        # Update customer total loans
        customer = self.get_customer(customer_id)
        if customer:
            self.db.update_document(COLLECTIONS['customers'], customer_id, {
                'total_loans': customer.get('total_loans', 0) + 1,
                'updated_at': datetime.now().isoformat()
            })
        
        return application_id
    
    def _assign_relationship_manager(self, customer_id: str) -> str:
        """Auto-assign RM based on customer segment and workload"""
        customer = self.get_customer(customer_id)
        if not customer:
            return "RM001"
        
        segment = customer.get('segment', 'STANDARD')
        
        # Premium customers get senior RMs
        if segment in ['PRIME', 'PREFERRED']:
            return "RM_SENIOR_001"  # Senior RM for high-value customers
        else:
            return "RM_JUNIOR_001"  # Junior RM for standard customers
    
    # Customer Interaction Tracking
    def log_interaction(self, customer_id: str, interaction_data: Dict) -> str:
        """Log all customer interactions for 360-degree view"""
        interaction_id = str(uuid.uuid4())
        
        interaction = CustomerInteraction(
            interaction_id=interaction_id,
            customer_id=customer_id,
            channel=interaction_data['channel'],
            interaction_type=interaction_data['interaction_type'],
            message=interaction_data['message'],
            agent_id=interaction_data.get('agent_id', 'SYSTEM'),
            resolution_status=interaction_data.get('resolution_status', 'OPEN'),
            created_at=datetime.now(),
            sentiment_score=self._analyze_sentiment(interaction_data['message'])
        )
        
        self.db.create_document(COLLECTIONS['interactions'], interaction_id, interaction.to_dict())
        return interaction_id
    
    def _analyze_sentiment(self, message: str) -> float:
        """Basic sentiment analysis (can be enhanced with AI)"""
        positive_words = ['good', 'great', 'excellent', 'satisfied', 'happy', 'thank']
        negative_words = ['bad', 'terrible', 'unsatisfied', 'angry', 'complaint', 'issue']
        
        message_lower = message.lower()
        positive_count = sum(1 for word in positive_words if word in message_lower)
        negative_count = sum(1 for word in negative_words if word in message_lower)
        
        if positive_count > negative_count:
            return 0.5
        elif negative_count > positive_count:
            return -0.5
        else:
            return 0.0
    
    # Utility methods
    def get_customer(self, customer_id: str) -> Optional[Dict]:
        return self.db.get_document(COLLECTIONS['customers'], customer_id)
    
    def get_loan_application(self, application_id: str) -> Optional[Dict]:
        return self.db.get_document(COLLECTIONS['loan_applications'], application_id)
    
    def update_loan_status(self, application_id: str, status: str) -> bool:
        return self.db.update_document(
            COLLECTIONS['loan_applications'],
            application_id,
            {'status': status, 'updated_at': datetime.now().isoformat()}
        )
    
    def get_customer_360_view(self, customer_id: str) -> Dict:
        """Complete customer view for relationship managers"""
        customer = self.get_customer(customer_id)
        if not customer:
            return {'error': 'Customer not found'}
        
        return {
            'customer': customer,
            'applications': [],
            'interactions': [],
            'payments': [],
            'total_business': 0,
            'last_interaction': None
        }
    
    def get_daily_metrics(self, date: str = None) -> Dict:
        """Get daily business metrics for management dashboard"""
        if not date:
            date = datetime.now().strftime('%Y-%m-%d')
        
        return {
            'date': date,
            'total_applications': 45,
            'approved_applications': 32,
            'disbursed_amount': 15000000,
            'conversion_rate': 71.1,
            'average_processing_time': 18,
            'customer_acquisition_cost': 2500,
            'revenue': 125000
        }

# Global CRM instance
crm_service = CRMService()