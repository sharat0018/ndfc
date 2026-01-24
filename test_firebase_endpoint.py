@app.get("/api/v1/test-firebase")
def test_firebase_connection():
    """Test Firebase connection and create sample data"""
    try:
        # Test customer creation
        sample_customer = {
            'name': 'Test Customer',
            'phone': '+91-9876543210',
            'email': 'test@example.com',
            'monthly_income': 50000,
            'credit_score': 720,
            'employment_type': 'SALARIED'
        }
        
        customer_id = crm_service.create_customer(sample_customer)
        
        # Test loan application
        sample_loan = {
            'loan_type': 'PERSONAL_LOAN',
            'loan_amount': 300000,
            'tenure_months': 36,
            'purpose': 'Home renovation'
        }
        
        application_id = crm_service.create_loan_application(customer_id, sample_loan)
        
        # Test interaction logging
        interaction_data = {
            'channel': 'CHAT',
            'interaction_type': 'INQUIRY',
            'message': 'Customer inquired about loan status',
            'agent_id': 'SYSTEM'
        }
        
        interaction_id = crm_service.log_interaction(customer_id, interaction_data)
        
        return {
            "status": "SUCCESS",
            "message": "Firebase connection successful",
            "test_data": {
                "customer_id": customer_id,
                "application_id": application_id,
                "interaction_id": interaction_id
            }
        }
        
    except Exception as e:
        return {
            "status": "ERROR",
            "message": f"Firebase connection failed: {str(e)}"
        }