import json
from pathlib import Path

class ServiceException(Exception):
    pass

def safe_call_crm(customer_id: str) -> dict:
    try:
        return load_customer_data(customer_id)
    except Exception as e:
        raise ServiceException(f"CRM service unavailable: {str(e)}")

def safe_call_bureau(customer_id: str) -> dict:
    try:
        return load_bureau_data(customer_id)
    except Exception as e:
        raise ServiceException(f"Bureau service unavailable: {str(e)}")

def load_customer_data(customer_id: str) -> dict:
    data_path = Path(__file__).parent.parent / "data" / "customers.json"
    if not data_path.exists():
        raise ServiceException("Customer data file not found")
    
    with open(data_path) as f:
        customers = json.load(f)
        for customer in customers:
            if customer.get("customer_id") == customer_id:
                return customer
    return {}

def load_bureau_data(customer_id: str) -> dict:
    data_path = Path(__file__).parent.parent / "data" / "bureau.json"
    if not data_path.exists():
        raise ServiceException("Bureau data file not found")
    
    with open(data_path) as f:
        bureau_records = json.load(f)
        for record in bureau_records:
            if record.get("customer_id") == customer_id:
                return record
    return {}

def check_kyc_status(customer_id: str) -> dict:
    customer = load_customer_data(customer_id)
    return {
        "kyc_complete": customer.get("kyc_complete", False),
        "pan_verified": customer.get("pan_verified", False),
        "aadhaar_verified": customer.get("aadhaar_verified", False),
        "bank_verified": customer.get("bank_verified", False)
    }
