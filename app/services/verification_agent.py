import uuid
from app.models.lending_models import BaseLoanApplication
from app.models.service_models import DocumentUploadRequest, DocumentUploadResponse
from app.services.kyc_crm_service import check_kyc_status
from app.core.config_loader import ConfigLoader

class VerificationAgent:
    def __init__(self):
        self.config = ConfigLoader()
        self.compliance_config = self.config.load("compliance_config")
        self.uploaded_docs = {}
    
    def verify_kyc(self, app: BaseLoanApplication) -> dict:
        kyc_status = check_kyc_status(app.applicant.customer_id)
        
        all_verified = all([
            kyc_status.get("pan_verified"),
            kyc_status.get("aadhaar_verified"),
            kyc_status.get("bank_verified")
        ])
        
        pending_docs = []
        if not kyc_status.get("pan_verified"):
            pending_docs.append("PAN")
        if not kyc_status.get("aadhaar_verified"):
            pending_docs.append("AADHAAR")
        if not kyc_status.get("bank_verified"):
            pending_docs.append("BANK_STATEMENT")
        
        uploaded_docs = self.uploaded_docs.get(app.applicant.customer_id, [])
        
        return {
            "kyc_complete": all_verified,
            "pending_documents": pending_docs,
            "uploaded_docs": uploaded_docs,
            "status": "VERIFIED" if all_verified else "PARTIAL" if uploaded_docs else "FAILED"
        }
    
    def handle_document_upload(self, req: DocumentUploadRequest) -> DocumentUploadResponse:
        doc_validation = self.compliance_config.get("document_validation", {})
        allowed_types = doc_validation.get("allowed_mime_types", {}).get(req.document_type, [])
        max_size = doc_validation.get("max_file_size_kb", 5120)
        min_size = doc_validation.get("min_file_size_kb", 10)
        
        if req.mime_type not in allowed_types:
            return DocumentUploadResponse(
                status="REJECTED",
                reason=f"Invalid MIME type. Allowed: {', '.join(allowed_types)}"
            )
        
        if req.file_size_kb > max_size:
            return DocumentUploadResponse(
                status="REJECTED",
                reason=f"File too large. Max: {max_size}KB"
            )
        
        if req.file_size_kb < min_size:
            return DocumentUploadResponse(
                status="REJECTED",
                reason=f"File too small. Min: {min_size}KB"
            )
        
        document_id = str(uuid.uuid4())
        
        if req.customer_id not in self.uploaded_docs:
            self.uploaded_docs[req.customer_id] = []
        self.uploaded_docs[req.customer_id].append(document_id)
        
        return DocumentUploadResponse(
            status="UPLOADED",
            document_id=document_id
        )
    
    def verify_documents(self, app: BaseLoanApplication, doc_list: list[str]) -> dict:
        required_docs = self._get_required_docs(app.loan_type)
        
        missing_docs = [doc for doc in required_docs if doc not in doc_list]
        
        return {
            "documents_complete": len(missing_docs) == 0,
            "required_documents": required_docs,
            "submitted_documents": doc_list,
            "missing_documents": missing_docs
        }
    
    def _get_required_docs(self, loan_type: str) -> list[str]:
        base_docs = ["PAN", "AADHAAR", "BANK_STATEMENT_6M", "PHOTO"]
        
        doc_map = {
            "PERSONAL_LOAN": base_docs + ["SALARY_SLIP_3M"],
            "HOME_LOAN": base_docs + ["SALARY_SLIP_3M", "PROPERTY_DOCS", "VALUATION_REPORT"],
            "BUSINESS_LOAN": base_docs + ["ITR_2Y", "GST_RETURNS", "BANK_STATEMENT_12M"],
            "VEHICLE_LOAN": base_docs + ["SALARY_SLIP_3M", "VEHICLE_INVOICE"],
            "LOAN_AGAINST_PROPERTY": base_docs + ["PROPERTY_DOCS", "VALUATION_REPORT"],
            "LOAN_AGAINST_SECURITIES": base_docs + ["DEMAT_STATEMENT", "PORTFOLIO_VALUATION"]
        }
        
        return doc_map.get(loan_type, base_docs)
