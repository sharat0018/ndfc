from abc import ABC, abstractmethod
from app.models.lending_models import BaseLoanApplication

class BaseSalesAgent(ABC):
    @abstractmethod
    def collect_and_normalize(self, raw_payload: dict) -> BaseLoanApplication:
        pass
    
    @abstractmethod
    def compute_initial_offers(self, app: BaseLoanApplication) -> dict:
        pass
    
    @abstractmethod
    def negotiate_terms(self, app: BaseLoanApplication, customer_prefs: dict) -> dict:
        pass
