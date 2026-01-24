from datetime import datetime
from app.database.firebase_client import firebase_client
from typing import Optional, List

class CustomerRepository:
    COLLECTION = "customers"
    
    @staticmethod
    def create(customer_id: str, data: dict) -> bool:
        data["created_at"] = datetime.now().isoformat()
        data["updated_at"] = datetime.now().isoformat()
        return firebase_client.create_document(CustomerRepository.COLLECTION, customer_id, data)
    
    @staticmethod
    def get(customer_id: str) -> Optional[dict]:
        return firebase_client.get_document(CustomerRepository.COLLECTION, customer_id)
    
    @staticmethod
    def update(customer_id: str, data: dict) -> bool:
        data["updated_at"] = datetime.now().isoformat()
        return firebase_client.update_document(CustomerRepository.COLLECTION, customer_id, data)

class LoanRepository:
    COLLECTION = "loans"
    
    @staticmethod
    def create(loan_id: str, data: dict) -> bool:
        data["created_at"] = datetime.now().isoformat()
        data["updated_at"] = datetime.now().isoformat()
        return firebase_client.create_document(LoanRepository.COLLECTION, loan_id, data)
    
    @staticmethod
    def get(loan_id: str) -> Optional[dict]:
        return firebase_client.get_document(LoanRepository.COLLECTION, loan_id)
    
    @staticmethod
    def get_by_customer(customer_id: str) -> List[dict]:
        return firebase_client.query_documents(LoanRepository.COLLECTION, [("customer_id", "==", customer_id)])
    
    @staticmethod
    def update(loan_id: str, data: dict) -> bool:
        data["updated_at"] = datetime.now().isoformat()
        return firebase_client.update_document(LoanRepository.COLLECTION, loan_id, data)

class ConsentRepository:
    COLLECTION = "consents"
    
    @staticmethod
    def create(consent_id: str, data: dict) -> bool:
        data["created_at"] = datetime.now().isoformat()
        return firebase_client.create_document(ConsentRepository.COLLECTION, consent_id, data)
    
    @staticmethod
    def get(consent_id: str) -> Optional[dict]:
        return firebase_client.get_document(ConsentRepository.COLLECTION, consent_id)
    
    @staticmethod
    def get_by_customer(customer_id: str) -> List[dict]:
        return firebase_client.query_documents(ConsentRepository.COLLECTION, [("customer_id", "==", customer_id)])

class DocumentRepository:
    COLLECTION = "documents"
    
    @staticmethod
    def create(document_id: str, data: dict) -> bool:
        data["uploaded_at"] = datetime.now().isoformat()
        return firebase_client.create_document(DocumentRepository.COLLECTION, document_id, data)
    
    @staticmethod
    def get(document_id: str) -> Optional[dict]:
        return firebase_client.get_document(DocumentRepository.COLLECTION, document_id)
    
    @staticmethod
    def get_by_loan(loan_id: str) -> List[dict]:
        return firebase_client.query_documents(DocumentRepository.COLLECTION, [("loan_id", "==", loan_id)])

class AuditRepository:
    COLLECTION = "audit_events"
    
    @staticmethod
    def create(event_id: str, data: dict) -> bool:
        return firebase_client.create_document(AuditRepository.COLLECTION, event_id, data)
    
    @staticmethod
    def get_by_session(session_id: str) -> List[dict]:
        return firebase_client.query_documents(AuditRepository.COLLECTION, [("session_id", "==", session_id)])
