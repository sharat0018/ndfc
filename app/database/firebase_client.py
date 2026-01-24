import firebase_admin
from firebase_admin import credentials, firestore, auth
from typing import Optional, Dict, List
import os

class FirebaseClient:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        cred_path = os.getenv("FIREBASE_CREDENTIALS", "firebase-credentials.json")
        
        if not firebase_admin._apps:
            if os.path.exists(cred_path):
                cred = credentials.Certificate(cred_path)
                firebase_admin.initialize_app(cred)
            else:
                firebase_admin.initialize_app()
        
        self.db = firestore.client()
        self._initialized = True
    
    def create_document(self, collection: str, document_id: str, data: dict) -> bool:
        try:
            self.db.collection(collection).document(document_id).set(data)
            return True
        except Exception as e:
            print(f"Error creating document: {e}")
            return False
    
    def get_document(self, collection: str, document_id: str) -> Optional[dict]:
        try:
            doc = self.db.collection(collection).document(document_id).get()
            return doc.to_dict() if doc.exists else None
        except Exception as e:
            print(f"Error getting document: {e}")
            return None
    
    def update_document(self, collection: str, document_id: str, data: dict) -> bool:
        try:
            self.db.collection(collection).document(document_id).update(data)
            return True
        except Exception as e:
            print(f"Error updating document: {e}")
            return False
    
    def query_documents(self, collection: str, filters: List[tuple] = None, limit: int = 100) -> List[dict]:
        try:
            query = self.db.collection(collection)
            
            if filters:
                for field, operator, value in filters:
                    query = query.where(field, operator, value)
            
            docs = query.limit(limit).stream()
            return [{"id": doc.id, **doc.to_dict()} for doc in docs]
        except Exception as e:
            print(f"Error querying documents: {e}")
            return []
    
    def delete_document(self, collection: str, document_id: str) -> bool:
        try:
            self.db.collection(collection).document(document_id).delete()
            return True
        except Exception as e:
            print(f"Error deleting document: {e}")
            return False

firebase_client = FirebaseClient()
