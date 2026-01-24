from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()
from app.core.orchestrator import Orchestrator
from app.core.session_service import SessionService
from app.models.common_models import ConsentStatus
from app.models.service_models import ServiceIntent, DocumentUploadRequest
from app.models.calculator_models import CalculatorRequest
from app.models.cross_sell_models import DsaHandoverRequest
from app.services.calculator_agent import CalculatorAgent
from app.services.verification_agent import VerificationAgent
from app.services.dsa_cross_sell_agent import DSACrossSellAgent
from app.services.master_agent import MasterAgent
from app.services.pdf_generator import PDFGenerator
from app.services.crm_service import crm_service
from app.services.credit_bureau_service import credit_bureau_service
from app.services.bank_statement_analyzer import bank_analyzer
from app.services.loan_rate_engine import rate_engine
from app.services.investment_service import router as investment_router
from fastapi.responses import FileResponse

app = FastAPI(title="NBFC Multi-Agent System", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"]
)

# Include investment router
app.include_router(investment_router)

orchestrator = Orchestrator()
calculator_agent = CalculatorAgent()
verification_agent = VerificationAgent()
dsa_agent = DSACrossSellAgent()
session_service = SessionService()
master_agent = MasterAgent()
pdf_generator = PDFGenerator()

class LoanApplicationRequest(BaseModel):
    type: str
    amount: float
    tenure_months: int
    purpose: Optional[str] = None
    applicant: dict
    bureau: dict
    session_id: Optional[str] = None
    property_value: Optional[float] = None
    property_city: Optional[str] = None
    property_type: Optional[str] = None
    ltv_requested: Optional[float] = None
    business_vintage_months: Optional[int] = None
    avg_monthly_turnover: Optional[float] = None
    gst_registered: Optional[bool] = None
    cash_heavy_business: Optional[bool] = None
    vehicle_type: Optional[str] = None
    asset_value: Optional[float] = None
    down_payment: Optional[float] = None
    portfolio_value: Optional[float] = None
    securities_type: Optional[str] = None
    channel: Optional[str] = None
    hybrid_term_flag: Optional[bool] = None

class ConsentRequest(BaseModel):
    session_id: str
    customer_id: str
    consent_status: str
    scope: list[str]
    channel: Optional[str] = None

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    user_context: Optional[dict] = None

@app.get("/")
def root():
    return {
        "service": "NBFC Multi-Agent System",
        "version": "1.0.0",
        "status": "active",
        "api_versions": ["v1", "v2"]
    }

@app.post("/api/v1/consent")
def set_consent(request: ConsentRequest):
    try:
        consent = ConsentStatus(
            status=request.consent_status,
            timestamp=datetime.now(),
            scope=request.scope,
            channel=request.channel
        )
        session_service.set_consent(request.session_id, request.customer_id, consent)
        return {"status": "SUCCESS", "message": "Consent recorded"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/v1/consent/{session_id}/{customer_id}")
def get_consent(session_id: str, customer_id: str):
    try:
        consent = session_service.get_consent(session_id, customer_id)
        return consent.model_dump()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/loan/apply")
def apply_loan(request: LoanApplicationRequest):
    try:
        result = orchestrator.execute(request.model_dump())
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/document/upload")
def upload_document(request: DocumentUploadRequest):
    try:
        result = verification_agent.handle_document_upload(request)
        return result.model_dump()
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/dsa/handover")
def dsa_handover(request: DsaHandoverRequest):
    try:
        result = dsa_agent.create_dsa_handover(request)
        return result.model_dump()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/service")
def service_request(request: dict):
    try:
        # Handle both ServiceIntent and ChatRequest formats
        if "message" in request:
            # Chat message format
            result = orchestrator.execute({
                "type": "CHAT",
                "message": request.get("message"),
                "session_id": request.get("session_id"),
                "user_context": request.get("user_context", {}),
                "intent_type": "CHAT_MESSAGE",
                "sector": "SERVICE"
            })
        else:
            # ServiceIntent format
            result = orchestrator.execute({
                "type": "SERVICE",
                **request
            })
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/calculator")
def calculate(request: CalculatorRequest):
    try:
        result = calculator_agent.execute(request)
        return result.model_dump()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/health")
def health_check():
    return {"status": "healthy", "service": "NBFC Multi-Agent System", "version": "v1"}

@app.post("/api/v1/chat")
def chat_message(request: ChatRequest):
    try:
        # Create a service request for chat
        chat_request = {
            "type": "CHAT",
            "message": request.message,
            "session_id": request.session_id,
            "user_context": request.user_context or {},
            "intent_type": "CHAT_MESSAGE",
            "sector": "SERVICE"
        }
        result = orchestrator.execute(chat_request)
        
        # Ensure proper response format for frontend
        if result and "result" in result:
            return {
                "status": "SUCCESS",
                "response": result["result"].get("response", "I'm here to help!"),
                "suggestions": result["result"].get("suggestions", []),
                "agent": result["result"].get("agent", "MASTER_AGENT"),
                "context": result["result"].get("context", {}),
                "session_id": result.get("session_id")
            }
        else:
            return {
                "status": "SUCCESS",
                "response": "I'm here to help! What can I do for you today?",
                "suggestions": ["Check loan eligibility", "View account balance", "Investment options", "Calculate EMI"],
                "agent": "MASTER_AGENT",
                "context": {},
                "session_id": request.session_id
            }
    except Exception as e:
        print(f"Chat error: {str(e)}")
        return {
            "status": "ERROR",
            "response": "I'm having trouble processing your request. Please try again.",
            "suggestions": ["Try again", "Contact support"],
            "agent": "MASTER_AGENT",
            "context": {},
            "session_id": request.session_id
        }

@app.get("/api/v2/health")
def health_check_v2():
    return {"status": "healthy", "service": "NBFC Multi-Agent System", "version": "v2", "message": "v2 endpoints coming soon"}

@app.get("/api/v1/test-download")
def test_download():
    """Test endpoint to verify PDF download functionality"""
    try:
        # Create test PDF
        loan_data = {
            'application_id': 'TEST123',
            'customer_name': 'Test User',
            'loan_amount': 500000,
            'tenure_years': 3,
            'interest_rate': 9.75,
            'emi': 16074,
            'loan_type': 'Personal Loan',
            'program_name': 'TEST PROGRAM',
            'processing_fee_percent': 0.50
        }
        
        downloads_dir = "downloads"
        os.makedirs(downloads_dir, exist_ok=True)
        
        pdf_filename = "test_sanction_letter.pdf"
        pdf_path = os.path.join(downloads_dir, pdf_filename)
        
        pdf_generator.generate_sanction_letter(loan_data, pdf_path)
        
        if os.path.exists(pdf_path):
            return FileResponse(
                path=pdf_path,
                filename=pdf_filename,
                media_type='application/pdf'
            )
        else:
            return {"error": "PDF generation failed"}
            
    except Exception as e:
        return {"error": f"Test download failed: {str(e)}"}

@app.get("/api/v1/generate-pdf/{application_id}")
def generate_pdf_direct(application_id: str, amount: float = 500000, tenure: int = 36, rate: float = 9.75, emi: int = 16074):
    """Generate and return PDF directly"""
    try:
        # Use URL parameters if provided, otherwise try session
        loan_amount = amount
        tenure_months = tenure
        
        tenure_years = tenure_months // 12
        
        loan_data = {
            'application_id': application_id,
            'customer_name': 'Rajesh Kumar',
            'loan_amount': int(loan_amount),
            'tenure_years': tenure_years,
            'interest_rate': rate,
            'emi': int(emi),
            'loan_type': 'Personal Loan',
            'program_name': 'INSTANT APPROVAL PROGRAM',
            'processing_fee_percent': 0.50
        }
        
        downloads_dir = "downloads"
        os.makedirs(downloads_dir, exist_ok=True)
        
        pdf_filename = f"sanction_letter_{application_id}.pdf"
        pdf_path = os.path.join(downloads_dir, pdf_filename)
        
        pdf_generator.generate_sanction_letter(loan_data, pdf_path)
        
        return FileResponse(
            path=pdf_path,
            filename=pdf_filename,
            media_type='application/pdf'
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/download/sanction/{application_id}")
def download_sanction_letter(application_id: str):
    try:
        # Get loan data from active sessions
        loan_amount = 500000  # Default from recent session
        tenure_years = 3
        rate = 9.75
        
        # Try to get from active session
        for session_id, session_data in session_service.sessions.items():
            context = session_data.get('context', {}).get('conversation', {})
            if context.get('applicationId') == application_id:
                loan_amount = context.get('loanAmount', loan_amount)
                tenure_years = context.get('tenure_months', 36) // 12
                break
        
        emi = int(loan_amount * rate/100/12 * (1 + rate/100/12)**(tenure_years*12) / ((1 + rate/100/12)**(tenure_years*12) - 1))
        
        loan_data = {
            'application_id': application_id,
            'customer_name': 'Rajesh Kumar',
            'loan_amount': loan_amount,
            'tenure_years': tenure_years,
            'interest_rate': rate,
            'emi': emi,
            'loan_type': 'Personal Loan',
            'program_name': 'INSTANT APPROVAL PROGRAM',
            'processing_fee_percent': 0.50
        }
        
        # Create downloads directory if it doesn't exist
        downloads_dir = "downloads"
        os.makedirs(downloads_dir, exist_ok=True)
        
        # Generate PDF in downloads directory
        pdf_filename = f"sanction_letter_{application_id}.pdf"
        pdf_path = os.path.join(downloads_dir, pdf_filename)
        
        pdf_generator.generate_sanction_letter(loan_data, pdf_path)
        
        # Check if file was created
        if not os.path.exists(pdf_path):
            raise HTTPException(status_code=500, detail="PDF generation failed")
        
        return FileResponse(
            path=pdf_path,
            filename=pdf_filename,
            media_type='application/pdf'
        )
    except Exception as e:
        print(f"Download error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Download failed: {str(e)}")

@app.get("/api/v1/download/agreement/{application_id}")
def download_loan_agreement(application_id: str, amount: float = 500000, tenure: int = 36, rate: float = 9.75, emi: int = 16074):
    try:
        loan_amount = amount
        tenure_months = tenure
        tenure_years = tenure_months // 12
        
        loan_data = {
            'application_id': application_id,
            'customer_name': 'Rajesh Kumar',
            'loan_amount': int(loan_amount),
            'tenure_years': tenure_years,
            'interest_rate': rate,
            'emi': int(emi)
        }
        
        # Create downloads directory
        downloads_dir = "downloads"
        os.makedirs(downloads_dir, exist_ok=True)
        
        pdf_filename = f"loan_agreement_{application_id}.pdf"
        pdf_path = os.path.join(downloads_dir, pdf_filename)
        
        pdf_generator.generate_loan_agreement(loan_data, pdf_path)
        
        if not os.path.exists(pdf_path):
            raise HTTPException(status_code=500, detail="PDF generation failed")
        
        return FileResponse(
            path=pdf_path,
            filename=pdf_filename,
            media_type='application/pdf'
        )
    except Exception as e:
        print(f"Agreement download error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Download failed: {str(e)}")

@app.post("/api/v1/crm/customer")
def create_customer(customer_data: dict):
    try:
        customer_id = crm_service.create_customer(customer_data)
        return {"status": "SUCCESS", "customer_id": customer_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/crm/customer/{customer_id}")
def get_customer_360(customer_id: str):
    try:
        customer_view = crm_service.get_customer_360_view(customer_id)
        return customer_view
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/crm/loan-application")
def create_loan_application(request: dict):
    try:
        customer_id = request.get("customer_id")
        loan_data = request.get("loan_data")
        
        # Get personalized rate
        customer = crm_service.get_customer(customer_id)
        if customer:
            rate_info = rate_engine.get_personalized_rate(
                customer, loan_data["loan_type"], loan_data["loan_amount"]
            )
            loan_data["interest_rate"] = rate_info["final_rate"]
        
        application_id = crm_service.create_loan_application(customer_id, loan_data)
        return {"status": "SUCCESS", "application_id": application_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/crm/credit-check")
def get_credit_score(request: dict):
    try:
        customer_id = request.get("customer_id")
        pan = request.get("pan")
        phone = request.get("phone")
        
        credit_data = credit_bureau_service.get_credit_score(customer_id, pan, phone)
        return {"status": "SUCCESS", "credit_data": credit_data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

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

if __name__ == "__main__":
    import uvicorn
    import socket
    
    def find_free_port(start_port=8000):
        for port in range(start_port, start_port + 10):
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.bind(('localhost', port))
                    return port
            except OSError:
                continue
        return None
    
    port = find_free_port(8000)
    if port:
        print(f"Starting server on http://localhost:{port}")
        uvicorn.run(app, host="127.0.0.1", port=port)
    else:
        print("No available ports found. Please close other applications using ports 8000-8009.")
