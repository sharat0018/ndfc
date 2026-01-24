import uuid
from datetime import datetime
from app.core.lending_product_router import LendingProductRouter
from app.core.audit_logger import AuditLogger
from app.core.config_loader import ConfigLoader
from app.core.session_service import SessionService
from app.models.common_models import ConsentStatus, AuditEvent, ErrorResponse
from app.services.pl_sales_agent import PLSalesAgent
from app.services.hl_sales_agent import HLSalesAgent
from app.services.bl_sales_agent import BLSalesAgent
from app.services.vehicle_sales_agent import VehicleSalesAgent
from app.services.lap_sales_agent import LAPSalesAgent
from app.services.las_sales_agent import LASSalesAgent
from app.services.eligibility_agent import EligibilityAgent
from app.services.verification_agent import VerificationAgent
from app.services.underwriting_agent import UnderwritingAgent
from app.services.dsa_cross_sell_agent import DSACrossSellAgent
from app.services.support_escalation_agent import SupportEscalationAgent
from app.services.sanction_service import generate_sanction_letter, generate_kfs
from app.services.kyc_crm_service import ServiceException
from app.models.cross_sell_models import CrossSellContext

class LendingSectorAgent:
    def __init__(self):
        self.product_router = LendingProductRouter()
        self.audit_logger = AuditLogger()
        self.config = ConfigLoader()
        self.compliance_config = self.config.load("compliance_config")
        self.session_service = SessionService()
        
        self.sales_agents = {
            "PERSONAL_LOAN": PLSalesAgent(),
            "HOME_LOAN": HLSalesAgent(),
            "BUSINESS_LOAN": BLSalesAgent(),
            "VEHICLE_LOAN": VehicleSalesAgent(),
            "LOAN_AGAINST_PROPERTY": LAPSalesAgent(),
            "LOAN_AGAINST_SECURITIES": LASSalesAgent()
        }
        
        self.eligibility_agent = EligibilityAgent()
        self.verification_agent = VerificationAgent()
        self.underwriting_agent = UnderwritingAgent()
        self.cross_sell_agent = DSACrossSellAgent()
        self.escalation_agent = SupportEscalationAgent()
    
    def process(self, request: dict, session_id: str) -> dict:
        print("🏦 LENDING SECTOR AGENT: Processing loan application")
        
        loan_type = self.product_router.route(request)
        print(f"   ✓ Product identified: {loan_type}")
        
        sales_agent = self.sales_agents.get(loan_type)
        if not sales_agent:
            return {"status": "ERROR", "message": f"No sales agent for {loan_type}"}
        
        print(f"   → Routing to {loan_type} SALES AGENT")
        
        try:
            application = sales_agent.collect_and_normalize(request)
            print(f"   ✓ Application normalized by Sales Agent")
        except Exception as e:
            return {"status": "ERROR", "message": f"Invalid application data: {str(e)}"}
        
        # Check consent before proceeding
        if self.compliance_config.get("require_consent_before_bureau"):
            # Check if consent provided in request
            consent_data = request.get("consent", {})
            
            if not consent_data.get("bureau_consent") or not consent_data.get("terms_accepted"):
                return {
                    "status": "CONSENT_REQUIRED",
                    "message": "Customer consent required before proceeding",
                    "required_scope": self.compliance_config.get("consent_scope_required", ["KYC_CHECK", "CREDIT_BUREAU_PULL"])
                }
            
            # Log consent granted
            self.audit_logger.log_event(AuditEvent(
                event_id=str(uuid.uuid4()),
                timestamp=datetime.now(),
                session_id=session_id,
                customer_id=application.applicant.customer_id,
                event_type="CONSENT",
                payload={"status": "GRANTED", "bureau_consent": True, "terms_accepted": True}
            ))
        
        application_id = f"APP{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        try:
            self.audit_logger.log_application(
                application_id=application_id,
                loan_type=loan_type,
                customer_id=application.applicant.customer_id,
                amount=application.amount
            )
            
            initial_offers = sales_agent.compute_initial_offers(application)
            
            print(f"\n   → Calling ELIGIBILITY AGENT...")
            eligibility = self.eligibility_agent.check_eligibility(application, initial_offers["base_rate"])
            print(f"   ✓ Eligibility check: {eligibility['status']}")
            
            if eligibility["status"] == "NOT_ELIGIBLE":
                return {
                    "status": "REJECTED",
                    "application_id": application_id,
                    "reason": eligibility.get("reason"),
                    "eligibility": eligibility,
                    "decision": {
                        "decision": "REJECT",
                        "reason_codes": [eligibility.get("reason_code", "NOT_ELIGIBLE")],
                        "approved_amount": 0
                    }
                }
            
            print(f"\n   → Calling VERIFICATION AGENT (KYC)...")
            kyc_result = self.verification_agent.verify_kyc(application)
            print(f"   ✓ KYC verification: {kyc_result['status']}")
            
            if kyc_result["status"] == "FAILED":
                return {
                    "status": "PENDING_KYC",
                    "application_id": application_id,
                    "kyc_status": kyc_result,
                    "message": "Please complete KYC verification"
                }
            
            print(f"\n   → Calling UNDERWRITING AGENT...")
            decision = self.underwriting_agent.underwrite(application, initial_offers["base_rate"])
            print(f"   ✓ Underwriting decision: {decision.decision}")
            print(f"      - Approved Amount: ₹{decision.approved_amount:,.0f}")
            print(f"      - Rate: {decision.approved_rate}%")
            print(f"      - Reason Codes: {decision.reason_codes}")
            
            self.audit_logger.log_event(AuditEvent(
                event_id=str(uuid.uuid4()),
                timestamp=datetime.now(),
                session_id=session_id,
                customer_id=application.applicant.customer_id,
                event_type="UNDERWRITING_DECISION",
                payload={"decision": decision.decision, "reason_codes": decision.reason_codes}
            ))
            
            if decision.decision == "REJECT":
                return {
                    "status": "REJECTED",
                    "application_id": application_id,
                    "decision": {
                        "decision": decision.decision,
                        "reason_codes": decision.reason_codes,
                        "approved_amount": decision.approved_amount,
                        "approved_rate": decision.approved_rate,
                        "approved_tenure": decision.approved_tenure
                    },
                    "message": "Application rejected based on credit policy"
                }
            
            if decision.decision == "MANUAL_REVIEW":
                escalation = self.escalation_agent.escalate_for_manual_review(
                    application_id=application_id,
                    reason_codes=decision.reason_codes,
                    context={"loan_type": loan_type, "amount": application.amount}
                )
                return {
                    "status": "MANUAL_REVIEW",
                    "application_id": application_id,
                    "decision": decision.model_dump(),
                    "escalation": escalation,
                    "message": "Application sent for manual review"
                }
            
            print(f"\n   → Calling DSA/CROSS-SELL AGENT...")
            cross_sell_context = CrossSellContext(
                loan_type=loan_type,
                decision=decision,
                applicant_segment=application.applicant.segment,
                monthly_income=application.applicant.monthly_income
            )
            
            packages = self.cross_sell_agent.generate_packages(cross_sell_context)
            recommended_package = self.cross_sell_agent.recommend_package(cross_sell_context)
            print(f"   ✓ Generated {len(packages)} cross-sell packages")
            
            print(f"\n   → Generating SANCTION LETTER...")
            sanction = generate_sanction_letter(application, decision)
            print(f"   ✓ Sanction letter generated: {sanction['sanction_id']}")
            print(f"\n🎉 LENDING SECTOR AGENT: Loan APPROVED!\n")
            
            self.audit_logger.log_event(AuditEvent(
                event_id=str(uuid.uuid4()),
                timestamp=datetime.now(),
                session_id=session_id,
                customer_id=application.applicant.customer_id,
                event_type="SANCTION_GENERATED",
                payload={"sanction_id": sanction["sanction_id"], "amount": decision.approved_amount}
            ))
            
            return {
                "status": "APPROVED" if decision.decision == "APPROVE" else "CONDITIONAL_APPROVAL",
                "application_id": application_id,
                "decision": decision.model_dump(),
                "sanction_letter": sanction,
                "cross_sell_packages": [p.model_dump() for p in packages],
                "recommended_package": recommended_package.model_dump() if recommended_package else None,
                "message": "Application approved successfully"
            }
        
        except ServiceException as e:
            self.audit_logger.log_event(AuditEvent(
                event_id=str(uuid.uuid4()),
                timestamp=datetime.now(),
                session_id=session_id,
                customer_id=application.applicant.customer_id,
                event_type="ERROR",
                payload={"error": str(e)}
            ))
            return {
                "status": "ERROR",
                "error_code": "SERVICE_UNAVAILABLE",
                "message": str(e)
            }
        except Exception as e:
            self.audit_logger.log_event(AuditEvent(
                event_id=str(uuid.uuid4()),
                timestamp=datetime.now(),
                session_id=session_id,
                customer_id=application.applicant.customer_id if 'application' in locals() else None,
                event_type="ERROR",
                payload={"error": str(e)}
            ))
            return {
                "status": "ERROR",
                "error_code": "INTERNAL_ERROR",
                "message": "An error occurred processing your application"
            }
