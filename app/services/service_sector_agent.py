from app.models.service_models import ServiceIntent, ServiceResponse
from app.services.servicing_agent import ServicingAgent
from app.core.audit_logger import AuditLogger
from app.database.firebase_client import FirebaseClient
from app.services.gemini_loan_agent import GeminiLoanAgent
from app.services.gemini_chat_agent import GeminiChatAgent
from app.services.hybrid_ai_agent import HybridAIAgent

class ServiceSectorAgent:
    def __init__(self):
        self.servicing_agent = ServicingAgent()
        self.audit_logger = AuditLogger()
        from app.core.session_service import SessionService
        self.session_service = SessionService()
        self.firebase_client = FirebaseClient()
        try:
            self.gemini_agent = GeminiLoanAgent()
            self.gemini_chat_agent = GeminiChatAgent()
            self.hybrid_ai = HybridAIAgent()
        except Exception as e:
            print(f"AI initialization failed: {e}")
            self.gemini_agent = None
            self.gemini_chat_agent = None
            self.hybrid_ai = None
    
    def process(self, request: dict, session_id: str) -> dict:
        if request.get("type") == "CHAT":
            return self.handle_chat_message(request, session_id)
        
        try:
            intent = ServiceIntent(**request)
        except Exception as e:
            return {"status": "ERROR", "message": f"Invalid service request: {str(e)}"}
        
        self.audit_logger.log("SERVICE_REQUEST", {
            "session_id": session_id,
            "intent_type": intent.intent_type,
            "customer_id": intent.customer_id,
            "loan_id": intent.loan_id
        })
        
        response = self.servicing_agent.handle_service_request(intent)
        return response.model_dump()
    
    def handle_chat_message(self, request: dict, session_id: str) -> dict:
        message = request.get("message", "")
        user_context = request.get("user_context", {})
        
        # STEP 1: Use Hybrid AI for spell correction and enhancement
        if self.hybrid_ai:
            try:
                ai_result = self.hybrid_ai.process_message(message, user_context)
                if ai_result["status"] == "SUCCESS" and ai_result.get("has_corrections"):
                    print(f"AI corrected: '{message}' → '{ai_result['corrected_message']}'")
                    message = ai_result["corrected_message"]
            except Exception as e:
                print(f"AI processing failed: {e}")
        
        # ABSOLUTE PRIORITY: Handle E-Sign completion FIRST
        if message.strip() == 'E-Sign All Documents':
            loan_amount = 550000  # Default
            package_type = "WEALTH_PROTECTION"
            rate = 0.0975
            monthly_emi = int(loan_amount * rate/12 * (1 + rate/12)**36 / ((1 + rate/12)**36 - 1))
            
            if session_id:
                self.session_service.update_context(session_id, "conversation", {
                    "step": "loan_completed",
                    "flow_completed": True
                })
            
            return {
                "status": "SUCCESS",
                "response": f"**✅ LOAN DISBURSED SUCCESSFULLY!**\n\n**🎉 CONGRATULATIONS! 🎉**\n\n**DISBURSAL CONFIRMATION:**\n• Loan Amount: ₹{loan_amount:,.0f}\n• Account Credited: HDFC Bank ****1234\n• Reference: TCFS001\n• Status: COMPLETED\n\n**LOAN DETAILS:**\n• Monthly EMI: ₹{monthly_emi:,}\n• First EMI: January 16, 2024\n• Tenure: 36 months\n• Rate: {rate*100:.2f}% p.a.\n\n**📱 WELCOME TO TATA CAPITAL FAMILY!**\n\n**What would you like to do next?**",
                "suggestions": ['⭐ Rate Experience', '🏦 Other Services', '📞 Help Desk', '🆕 New Application'],
                "agent": "COMPLETION_AGENT",
                "context": {"step": "loan_completed", "flow_completed": True}
            }
        
        # Clear session for fresh start if needed
        if session_id:
            self.clear_session_if_needed(session_id, message)
        
        # Get conversation context from session
        session = self.session_service.get_session(session_id)
        conversation_context = session.get("context", {}).get("conversation", {})
        
        message_lower = message.lower()
        
        print(f"DEBUG: Message: '{message}', Session: {session_id}, Context: {conversation_context}")
        print(f"DEBUG: Step is: {conversation_context.get('step')}")
        print(f"DEBUG: Message lower: {message_lower}")
        print(f"DEBUG: E-sign check: {'e-sign' in message_lower or 'sign' in message_lower}")
        
        # Handle specific loan requests first - check session context for existing amount
        if 'home renovation' in message_lower or 'renovation' in message_lower:
            # Check if amount is already in session context
            existing_amount = conversation_context.get("loanAmount")
            
            if existing_amount:
                # Amount already exists, proceed to tenure
                if session_id:
                    self.session_service.update_context(session_id, "conversation", {
                        "loanAmount": existing_amount,
                        "loanType": "personal",
                        "purpose": "home renovation",
                        "step": "tenure"
                    })
                
                return {
                    "status": "SUCCESS",
                    "response": f"**Personal Loan for Home Renovation**\n\n**Loan Details:**\n• Amount: ₹{existing_amount:,}\n• Purpose: Home renovation\n\n**Select Loan Tenure:**\n\nChoose your preferred repayment period:",
                    "suggestions": ['12 months', '24 months', '36 months', '48 months', '60 months'],
                    "agent": "LENDING_AGENT",
                    "context": {"loanAmount": existing_amount, "loanType": "personal", "purpose": "home renovation", "step": "tenure"}
                }
            else:
                # Check if amount is in current message
                import re
                amount_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:lakh|lac)', message_lower)
                if amount_match:
                    amount_lakhs = float(amount_match.group(1))
                    amount_value = int(amount_lakhs * 100000)
                    
                    if session_id:
                        self.session_service.update_context(session_id, "conversation", {
                            "loanAmount": amount_value,
                            "loanType": "personal",
                            "purpose": "home renovation",
                            "step": "tenure"
                        })
                    
                    return {
                        "status": "SUCCESS",
                        "response": f"**Personal Loan for Home Renovation**\n\n**Loan Details:**\n• Amount: ₹{amount_value:,} ({amount_lakhs} Lakhs)\n• Purpose: Home renovation\n\n**Select Loan Tenure:**\n\nChoose your preferred repayment period:",
                        "suggestions": ['12 months', '24 months', '36 months', '48 months', '60 months'],
                        "agent": "LENDING_AGENT",
                        "context": {"loanAmount": amount_value, "loanType": "personal", "purpose": "home renovation", "step": "tenure"}
                    }
                else:
                    # No amount found, ask for it
                    if session_id:
                        self.session_service.update_context(session_id, "conversation", {
                            "loanType": "personal",
                            "purpose": "home renovation",
                            "step": "amount"
                        })
                    return {
                        "status": "SUCCESS",
                        "response": "**Personal Loan for Home Renovation**\n\nPerfect choice! Transform your home with our quick personal loan.\n\n**Features:**\n• Instant approval\n• Competitive rates\n• Flexible tenure\n• Minimal documentation\n\n**What loan amount do you need?**\n\nEnter amount in lakhs (e.g., 3 for ₹3 lakhs)",
                        "suggestions": ['2', '3', '5', '7'],
                        "agent": "LENDING_AGENT",
                        "context": {"loanType": "personal", "purpose": "home renovation", "step": "amount"}
                    }
        
        # Handle personal loan selection from previous context
        if message_lower == 'personal loan' and conversation_context.get("step") == "loan_selection":
            if session_id:
                self.session_service.update_context(session_id, "conversation", {
                    "loanType": "personal",
                    "step": "amount"
                })
            return {
                "status": "SUCCESS",
                "response": "**Personal Loan Application**\n\nInstant Pre-Approval Available!\n\n**Features:**\n• Amount: Up to ₹6,00,000\n• Rate: 10.5% p.a.\n• Processing: 2 hours\n• Minimal docs\n\n**What loan amount do you need?**\n\nEnter amount in lakhs (e.g., 3 for ₹3 lakhs)",
                "suggestions": ['1', '3', '5', '8'],
                "agent": "LENDING_AGENT",
                "context": {"loanType": "personal", "step": "amount"}
            }
        
        if self.is_numeric_input(message_lower) and conversation_context.get("step") == "amount":
            print(f"DEBUG: Handling amount selection for: {message}")
            return self.handle_amount_selection(message, user_context, conversation_context, session_id)
        elif self.is_numeric_input(message_lower):
            print(f"DEBUG: Numeric input but step is: {conversation_context.get('step')}")
        
        # Check for amount in message first
        import re
        
        # Check for lakhs/crores first
        amount_pattern = r'(\d+(?:\.\d+)?)\s*(?:lakh|lac|lack)'
        amount_match = re.search(amount_pattern, message_lower)
        
        # Check for direct rupee amounts
        if not amount_match:
            rupee_pattern = r'(?:rupees?|rs\.?|₹)\s*(\d+(?:,\d+)*(?:\.\d+)?)|\b(\d{4,})\b'
            rupee_match = re.search(rupee_pattern, message_lower)
            if rupee_match:
                amount_str = rupee_match.group(1) or rupee_match.group(2)
                amount_value = int(amount_str.replace(',', ''))
                amount_text = f"₹{amount_value:,}"
                
                # Extract purpose if mentioned
                purpose = None
                if any(word in message_lower for word in ['house', 'home', 'build', 'construction']):
                    purpose = "home construction"
                elif any(word in message_lower for word in ['medical', 'health', 'hospital']):
                    purpose = "medical expenses"
                elif any(word in message_lower for word in ['education', 'college', 'school', 'fees']):
                    purpose = "education"
                elif any(word in message_lower for word in ['business', 'shop', 'office']):
                    purpose = "business"
                
                # If purpose is found, ask for tenure; otherwise ask for purpose
                if purpose:
                    if session_id:
                        self.session_service.update_context(session_id, "conversation", {
                            "loanAmount": amount_value,
                            "loanType": "personal",
                            "purpose": purpose,
                            "step": "tenure"
                        })
                    return {
                        "status": "SUCCESS",
                        "response": f"**Loan Details:**\n• Amount: {amount_text}\n• Purpose: {purpose}\n\n**Select Loan Tenure:**\n\nChoose your preferred repayment period:",
                        "suggestions": ['12 months', '24 months', '36 months', '48 months', '60 months'],
                        "agent": "LENDING_AGENT",
                        "context": {"loanAmount": amount_value, "loanType": "personal", "purpose": purpose, "step": "tenure"}
                    }
                else:
                    if session_id:
                        self.session_service.update_context(session_id, "conversation", {
                            "loanAmount": amount_value,
                            "loanType": "personal",
                            "step": "purpose"
                        })
                    return {
                        "status": "SUCCESS",
                        "response": f"**Loan Amount: {amount_text}**\n\n**What's the loan purpose?**",
                        "suggestions": ['Home renovation', 'Medical expenses', 'Education', 'Business', 'Debt consolidation'],
                        "agent": "LENDING_AGENT",
                        "context": {"loanAmount": amount_value, "loanType": "personal", "step": "purpose"}
                    }
        
        # Handle lakhs/crores
        if amount_match:
            amount_lakhs = float(amount_match.group(1))
            amount_value = int(amount_lakhs * 100000)
            
            # Extract purpose if mentioned
            purpose = None
            if any(word in message_lower for word in ['house', 'home', 'build', 'construction']):
                purpose = "home construction"
            elif any(word in message_lower for word in ['medical', 'health', 'hospital']):
                purpose = "medical expenses"
            elif any(word in message_lower for word in ['education', 'college', 'school', 'fees']):
                purpose = "education"
            elif any(word in message_lower for word in ['business', 'shop', 'office']):
                purpose = "business"
            
            # If purpose is found, ask for tenure; otherwise ask for purpose
            if purpose:
                if session_id:
                    self.session_service.update_context(session_id, "conversation", {
                        "loanAmount": amount_value,
                        "loanType": "personal",
                        "purpose": purpose,
                        "step": "tenure"
                    })
                return {
                    "status": "SUCCESS",
                    "response": f"**Loan Details:**\n• Amount: ₹{amount_value:,} ({amount_lakhs} Lakhs)\n• Purpose: {purpose}\n\n**Select Loan Tenure:**\n\nChoose your preferred repayment period:",
                    "suggestions": ['12 months', '24 months', '36 months', '48 months', '60 months'],
                    "agent": "LENDING_AGENT",
                    "context": {"loanAmount": amount_value, "loanType": "personal", "purpose": purpose, "step": "tenure"}
                }
            else:
                if session_id:
                    self.session_service.update_context(session_id, "conversation", {
                        "loanAmount": amount_value,
                        "loanType": "personal",
                        "step": "purpose"
                    })
                return {
                    "status": "SUCCESS",
                    "response": f"**Loan Amount: ₹{amount_value:,} ({amount_lakhs} Lakhs)**\n\n**What's the loan purpose?**",
                    "suggestions": ['Home renovation', 'Medical expenses', 'Education', 'Business', 'Debt consolidation'],
                    "agent": "LENDING_AGENT",
                    "context": {"loanAmount": amount_value, "loanType": "personal", "step": "purpose"}
                }
        elif any(word in message_lower for word in ['lakh', 'crore']) or self.is_amount_input(message_lower):
            return self.handle_amount_input(message, user_context, session_id)
        
        if conversation_context.get("step") == "tenure":
            return self.handle_tenure_selection(message, user_context, conversation_context, session_id)
        elif conversation_context.get("step") == "purpose":
            print(f"DEBUG: Handling purpose selection for: {message}")
            return self.handle_purpose_selection(message, user_context, conversation_context, session_id)
        elif conversation_context.get("step") == "confirmation":
            print(f"DEBUG: Handling confirmation for: {message}")
            return self.handle_confirmation(message, user_context, conversation_context, session_id)
        elif conversation_context.get("step") == "amount":
            # Already handled above, but adding for clarity
            pass
        elif not conversation_context.get("step") and any(phrase in message_lower for phrase in ['home loan', 'personal loan', 'car loan', 'business loan', 'loan', 'apply', 'eligib']):
            return self.handle_lending_chat(message, user_context, session_id)

        elif conversation_context.get("step") == "verification":
            return self.handle_verification_flow(message, user_context, conversation_context, session_id)
        elif any(word in message_lower for word in ['upload', 'verify', 'kyc']) and conversation_context.get("step") not in ["sanction_approved", "document_signing", "loan_completed"]:
            return self.handle_verification_flow(message, user_context, conversation_context, session_id)
        elif conversation_context.get("step") == "cross_sell" or any(word in message_lower for word in ['best value', 'insurance', 'sip', 'combo', 'package']):
            return self.handle_underwriting_flow(message, user_context, conversation_context, session_id, session)
        elif conversation_context.get("step") == "underwriting" or any(word in message_lower for word in ['proceed', 'assessment', 'credit', 'underwriting']):
            return self.handle_underwriting_flow(message, user_context, conversation_context, session_id, session)
        elif conversation_context.get("step") in ["sanction_approved", "sanction"]:
            print(f"DEBUG: In sanction block")
            if 'e-sign' in message_lower or 'sign' in message_lower:
                print(f"DEBUG: E-sign detected, completing loan")
                # Complete the loan directly
                if session_id:
                    self.session_service.update_context(session_id, "conversation", {
                        "step": "loan_completed",
                        "flow_completed": True
                    })
                return {
                    "status": "SUCCESS",
                    "response": "**✅ LOAN DISBURSED!**\n\n**🎉 CONGRATULATIONS!**\n\n**Amount: ₹500,000**\n**EMI: ₹16,074/month**\n**Tenure: 36 months**\n\n**Thank you for choosing Tata Capital!**",
                    "suggestions": ['⭐ Rate Experience', '🆕 New Application'],
                    "agent": "COMPLETION_AGENT",
                    "context": {"step": "loan_completed", "flow_completed": True}
                }
            else:
                print(f"DEBUG: No e-sign, going to sanction flow")
                return self.handle_sanction_flow(message, user_context, conversation_context, session_id, session)
        elif conversation_context.get("step") == "document_signing":
            return self.handle_sanction_flow(message, user_context, conversation_context, session_id, session)
        elif conversation_context.get("step") in ["disbursal_completed", "loan_completed"] or any(word in message_lower for word in ['rate', 'experience', 'services', 'help']):
            return self.handle_completion_flow(message, user_context, conversation_context, session_id)
        elif any(word in message_lower for word in ['new application', 'apply again', 'fresh application', 'start over']):
            # Clear session and start fresh
            if session_id:
                self.session_service.clear_context(session_id)
            return self.handle_lending_chat("loan", user_context, session_id)
        elif any(word in message_lower for word in ['status', 'track', 'application']):
            return self.handle_servicing_chat(message, user_context, conversation_context)
        elif any(word in message_lower for word in ['invest', 'sip', 'mutual', 'fund']):
            return self.handle_wealth_chat(message, user_context)
        elif any(word in message_lower for word in ['balance', 'account', 'transaction']):
            return self.handle_banking_chat(message, user_context)
        else:
            # Check if we're in sanction step before falling back
            if conversation_context.get("step") in ["sanction", "sanction_approved"]:
                print(f"DEBUG: In ELSE block but step is sanction, handling it")
                if 'e-sign' in message_lower or 'sign' in message_lower:
                    if session_id:
                        self.session_service.update_context(session_id, "conversation", {
                            "step": "loan_completed",
                            "flow_completed": True
                        })
                    return {
                        "status": "SUCCESS",
                        "response": "**✅ LOAN DISBURSED!**\n\n**🎉 CONGRATULATIONS!**\n\n**Amount: ₹500,000**\n**EMI: ₹16,074/month**\n**Tenure: 36 months**\n\n**Thank you for choosing Tata Capital!**",
                        "suggestions": ['⭐ Rate Experience', '🆕 New Application'],
                        "agent": "COMPLETION_AGENT",
                        "context": {"step": "loan_completed", "flow_completed": True}
                    }
            # Don't fall back to general chat if we have a valid conversation context
            if conversation_context.get("step") == "loan_selection":
                return self.handle_lending_chat(message, user_context, session_id)
            else:
                print(f"DEBUG: Falling back to general chat")
                return self.handle_general_chat(message, user_context)
    
    def clear_session_if_needed(self, session_id: str, message: str):
        """Clear session for fresh start on certain keywords"""
        fresh_start_keywords = ['hello', 'hi', 'start', 'new', 'fresh', 'begin']
        if any(word in message.lower() for word in fresh_start_keywords):
            self.session_service.clear_context(session_id)
    
    def is_loan_query(self, message: str, context: dict) -> bool:
        """Check if message is loan-related and should use Gemini"""
        loan_keywords = ['loan', 'lakh', 'crore', 'emi', 'interest', 'borrow', 'need money', 'finance']
        # Only use Gemini for initial loan requests, not during flow
        return any(word in message.lower() for word in loan_keywords) and not context.get('step')
    
    def process_with_gemini(self, message: str, user_context: dict, conversation_context: dict, session_id: str) -> dict:
        """Process loan queries through Gemini"""
        try:
            gemini_response = self.gemini_agent.process_message(message, session_id)
            
            if gemini_response['status'] == 'SUCCESS':
                loan_details = gemini_response.get('loan_details')
                quote_data = gemini_response.get('quote_data')
                
                if loan_details:
                    # Update session with extracted data
                    if session_id:
                        self.session_service.update_context(session_id, "conversation", {
                            "loanAmount": loan_details['amount'],
                            "loanType": loan_details['loan_type'],
                            "purpose": loan_details['purpose'],
                            "step": "confirmation"
                        })
                    
                    # Format response with EMI if available
                    response_text = f"**Loan Application Summary**\n\n• Amount: ₹{loan_details['amount']:,}\n• Purpose: {loan_details['purpose']}\n• Type: {loan_details['loan_type'].title()} Loan\n\n"
                    
                    if quote_data:
                        response_text += f"**EMI Details:**\n• Monthly EMI: **₹{quote_data['emi']:,}**\n• Interest Rate: {quote_data['interest_rate']}% p.a.\n• Total Interest: ₹{quote_data['total_interest']:,}\n\n"
                    
                    response_text += "**Next Steps:**\n1. Document verification\n2. Credit assessment\n3. Approval & disbursal\n\nReady to proceed?"
                    
                    return {
                        "status": "SUCCESS",
                        "response": response_text,
                        "suggestions": ['Yes, proceed', 'Change amount', 'Change purpose', 'Talk to agent'],
                        "agent": "GEMINI_LOAN_AGENT",
                        "context": {
                            "loanAmount": loan_details['amount'],
                            "loanType": loan_details['loan_type'],
                            "purpose": loan_details['purpose'],
                            "step": "confirmation"
                        }
                    }
                else:
                    # Just return Gemini's response if no structured data
                    return {
                        "status": "SUCCESS",
                        "response": gemini_response['response'],
                        "suggestions": ['Check eligibility', 'Calculate EMI', 'Apply now', 'Talk to expert'],
                        "agent": "GEMINI_LOAN_AGENT",
                        "context": conversation_context
                    }
        except Exception as e:
            print(f"Gemini processing failed: {e}")
        
        # Fallback to regular processing
        return self.handle_lending_chat(message, user_context, session_id)
    
    def get_loan_suggestions(self, message: str, context: dict) -> list:
        """Generate contextual suggestions"""
        if any(word in message.lower() for word in ['amount', 'how much']):
            return ['₹2 Lakhs', '₹5 Lakhs', '₹10 Lakhs', 'Custom amount']
        elif any(word in message.lower() for word in ['tenure', 'years', 'months']):
            return ['12 months', '24 months', '36 months', '60 months']
        elif any(word in message.lower() for word in ['purpose', 'why']):
            return ['Medical expenses', 'Home renovation', 'Education', 'Business']
        else:
            return ['Check eligibility', 'Calculate EMI', 'Apply now', 'Talk to expert']
    
    def get_loan_amount_from_session(self, session_data: dict) -> int:
        """Extract actual loan amount from session history"""
        # First check conversation context
        conversation_context = session_data.get('context', {}).get('conversation', {})
        if conversation_context.get('loanAmount'):
            return int(conversation_context['loanAmount'])
        
        # Fallback to history search
        loan_amount = 300000  # Default
        for entry in session_data.get('history', []):
            if 'loanAmount' in str(entry):
                try:
                    import re
                    match = re.search(r'loanAmount["\']?:\s*([0-9.]+)', str(entry))
                    if match:
                        loan_amount = int(float(match.group(1)))
                        break
                except:
                    pass
        return loan_amount
    
    def is_amount_input(self, message: str) -> bool:
        import re
        return bool(re.match(r'^\d+(\.\d+)?$', message.strip())) or any(word in message for word in ['amount', 'rupee'])
    
    def is_numeric_input(self, message: str) -> bool:
        import re
        return bool(re.match(r'^\d+(\.\d+)?$', message.strip()))
    
    def handle_amount_selection(self, message: str, user_context: dict, conversation_context: dict, session_id: str = None) -> dict:
        num = float(message.strip())
        
        if 1 <= num <= 1000:
            amount_value = num * 100000
            amount_text = f"Rs.{num} Lakhs (Rs.{amount_value:,.0f})"
        else:
            amount_value = num
            amount_text = f"Rs.{num:,.0f}"
        
        loan_type = conversation_context.get("loanType", "personal")
        print(f"DEBUG: Amount selection - loan_type: {loan_type}, conversation_context: {conversation_context}")
        
        if loan_type == "personal":
            suggestions = ['Home renovation', 'Debt consolidation', 'Medical expenses', 'Education']
            next_steps = "1. Document verification\n2. Credit check\n3. Approval\n4. Disbursal"
            print(f"DEBUG: Using personal loan flow")
        else:
            suggestions = ['Home purchase', 'Home renovation', 'Investment property', 'Debt consolidation']
            next_steps = "1. Property selection\n2. Document upload\n3. Verification\n4. Approval & disbursal"
            print(f"DEBUG: Using home loan flow for loan_type: {loan_type}")
        
        # Update session context
        if session_id:
            self.session_service.update_context(session_id, "conversation", {
                "loanAmount": amount_value, 
                "loanType": loan_type, 
                "step": "purpose"
            })
            # Verify the update
            updated_session = self.session_service.get_session(session_id)
            print(f"DEBUG: Updated amount context: {updated_session}")
        
        return {
            "status": "SUCCESS",
            "response": f"**{loan_type.title()} Loan Amount: {amount_text}**\n\nGreat choice! Next steps:\n\n{next_steps}\n\nWhat's the loan purpose?",
            "suggestions": suggestions,
            "agent": "LENDING_AGENT",
            "context": {"loanAmount": amount_value, "loanType": loan_type, "step": "purpose"}
        }
    
    def handle_purpose_selection(self, message: str, user_context: dict, conversation_context: dict, session_id: str = None) -> dict:
        loan_amount = conversation_context.get("loanAmount", 1000000)
        loan_type = conversation_context.get("loanType", "personal")
        
        if session_id:
            self.session_service.update_context(session_id, "conversation", {
                "loanAmount": loan_amount, 
                "loanType": loan_type, 
                "purpose": message,
                "step": "tenure"
            })
        
        return {
            "status": "SUCCESS",
            "response": f"**Loan Purpose: {message}**\n\n**Select Loan Tenure:**\n\nChoose your preferred repayment period:",
            "suggestions": ['12 months', '24 months', '36 months', '48 months', '60 months'],
            "agent": "LENDING_AGENT",
            "context": {"loanAmount": loan_amount, "loanType": loan_type, "purpose": message, "step": "tenure"}
        }
    
    def handle_tenure_selection(self, message: str, user_context: dict, conversation_context: dict, session_id: str = None) -> dict:
        import re
        tenure_match = re.search(r'(\d+)\s*months?', message.lower())
        tenure_months = int(tenure_match.group(1)) if tenure_match else 36
        
        loan_amount = conversation_context.get("loanAmount", 1000000)
        loan_type = conversation_context.get("loanType", "personal")
        purpose = conversation_context.get("purpose", "general")
        rate = 0.105
        
        monthly_emi = int(loan_amount * rate/12 * (1 + rate/12)**tenure_months / ((1 + rate/12)**tenure_months - 1))
        
        if session_id:
            self.session_service.update_context(session_id, "conversation", {
                "loanAmount": loan_amount,
                "loanType": loan_type,
                "purpose": purpose,
                "tenure_months": tenure_months,
                "step": "confirmation"
            })
        
        return {
            "status": "SUCCESS",
            "response": f"**Loan Summary:**\n\n• Amount: ₹{loan_amount:,}\n• Purpose: {purpose}\n• Tenure: {tenure_months} months\n• EMI: ₹{monthly_emi:,}/month\n• Rate: 10.5% p.a.\n\n**Next Steps:**\n1. Document verification\n2. Credit assessment\n3. Approval & disbursal\n\nReady to proceed?",
            "suggestions": ['Yes, proceed', 'Change tenure', 'Modify amount', 'Talk to agent'],
            "agent": "LENDING_AGENT",
            "context": {"loanAmount": loan_amount, "loanType": loan_type, "purpose": purpose, "tenure_months": tenure_months, "step": "confirmation"}
        }
    
    def handle_confirmation(self, message: str, user_context: dict, conversation_context: dict, session_id: str = None) -> dict:
        if any(word in message.lower() for word in ['yes', 'proceed', 'confirm']):
                # Update session context to verification step
            if session_id:
                self.session_service.update_context(session_id, "conversation", {
                    "applicationId": "APP123456", 
                    "step": "verification",
                    "loanAmount": conversation_context.get("loanAmount"),
                    "loanType": conversation_context.get("loanType"),
                    "purpose": conversation_context.get("purpose")
                })
            
            return {
                "status": "SUCCESS",
                "response": "**Application Submitted Successfully!**\n\n**Application ID: APP123456**\n\n**Next Step: Document Verification**\n\n**Required Documents:**\n• PAN Card\n• Aadhaar Card\n• Salary Slips (3 months)\n• Bank Statements (6 months)\n• Form 16\n\n**Upload Methods:**\n• WhatsApp: +91-9876543210\n• Email: docs@nbfc.com\n• Mobile App\n\nReady to upload documents?",
                "suggestions": ['Upload documents', 'WhatsApp upload', 'Email documents', 'Skip for now'],
                "agent": "VERIFICATION_AGENT",
                "context": {"applicationId": "APP123456", "step": "verification"}
            }
        elif 'change amount' in message.lower():
            if session_id:
                self.session_service.update_context(session_id, "conversation", {
                    "loanType": conversation_context.get("loanType", "personal"),
                    "step": "amount"
                })
            return {
                "status": "SUCCESS",
                "response": "**What loan amount do you need?**\n\nEnter amount in lakhs (e.g., 2.5 for ₹2.5 lakhs)",
                "suggestions": ['1', '2.5', '5', '7.5'],
                "agent": "LENDING_AGENT",
                "context": {"step": "amount", "loanType": conversation_context.get("loanType", "personal")}
            }
        elif 'change purpose' in message.lower():
            if session_id:
                self.session_service.update_context(session_id, "conversation", {
                    "step": "purpose",
                    "loanAmount": conversation_context.get("loanAmount"),
                    "loanType": conversation_context.get("loanType")
                })
            return {
                "status": "SUCCESS",
                "response": "**What's the loan purpose?**",
                "suggestions": ['Home renovation', 'Medical expenses', 'Education', 'Debt consolidation'],
                "agent": "LENDING_AGENT",
                "context": {"step": "purpose", "loanAmount": conversation_context.get("loanAmount"), "loanType": conversation_context.get("loanType")}
            }
        else:
            return {
                "status": "SUCCESS",
                "response": "**How would you like to modify your application?**\n\n**Available Options:**\n• Change loan amount\n• Update loan purpose\n• Select different loan type\n• Talk to our loan expert\n\nWhat would you like to change?",
                "suggestions": ['Change amount', 'Change purpose', 'Different loan type', 'Talk to expert'],
                "agent": "LENDING_AGENT",
                "context": conversation_context
            }
    
    def handle_amount_input(self, message: str, user_context: dict, session_id: str = None) -> dict:
        import re
        
        amount_text = message.strip()
        amount_value = 0
        
        if 'lakh' in message:
            match = re.search(r'(\d+(?:\.\d+)?)\s*lakh', message)
            if match:
                amount_value = float(match.group(1)) * 100000
                amount_text = f"Rs.{match.group(1)} Lakhs (Rs.{amount_value:,.0f})"
        elif 'crore' in message:
            match = re.search(r'(\d+(?:\.\d+)?)\s*crore', message)
            if match:
                amount_value = float(match.group(1)) * 10000000
                amount_text = f"Rs.{match.group(1)} Crores (Rs.{amount_value:,.0f})"
        elif re.match(r'^\d+(\.\d+)?$', message.strip()):
            num = float(message.strip())
            if num >= 1 and num <= 1000:
                amount_value = num * 100000
                amount_text = f"Rs.{num} Lakhs (Rs.{amount_value:,.0f})"
            else:
                amount_value = num
                amount_text = f"Rs.{num:,.0f}"
        
        # Update session with amount
        if session_id:
            self.session_service.update_context(session_id, "conversation", {
                "loanAmount": amount_value,
                "loanType": "personal",
                "step": "purpose"
            })
        
        return {
            "status": "SUCCESS",
            "response": f"**Personal Loan Amount: {amount_text}**\n\nGreat choice! Next steps:\n\n1. Document verification\n2. Credit check\n3. Approval\n4. Disbursal\n\nWhat's the loan purpose?",
            "suggestions": ['Home renovation', 'Medical expenses', 'Education', 'Debt consolidation'],
            "agent": "LENDING_AGENT",
            "context": {"loanAmount": amount_value, "loanType": "personal", "step": "purpose"}
        }
    
    def handle_lending_chat(self, message: str, user_context: dict, session_id: str = None) -> dict:
        income = user_context.get('income', 50000)
        credit_score = user_context.get('credit_score', 700)
        message_lower = message.lower()
        
        if 'home loan' in message_lower or message_lower == 'home loan':
            max_loan = income * 15
            if session_id:
                self.session_service.update_context(session_id, "conversation", {
                    "loanType": "home", 
                    "step": "amount"
                })
            
            return {
                "status": "SUCCESS",
                "response": f"**Home Loan Application**\n\nDream Home Financing:\n• Amount: Up to Rs.{max_loan:,}\n• Rate: 8.5% p.a.\n• Tenure: Up to 30 years\n• LTV: 80%\n• Processing: FREE\n• PMAY subsidy available\n\nWhat loan amount do you need?",
                "suggestions": ['25', '50', '75', '100'],
                "agent": "LENDING_AGENT",
                "context": {"loanType": "home", "step": "amount"}
            }
        elif 'personal loan' in message_lower or message_lower == 'personal loan':
            max_loan = income * 8
            rate = '10.5%' if credit_score > 750 else '12%'
            if session_id:
                self.session_service.update_context(session_id, "conversation", {
                    "loanType": "personal", 
                    "step": "amount"
                })
            
            return {
                "status": "SUCCESS",
                "response": f"**Personal Loan Application**\n\nInstant Pre-Approval:\n• Amount: Up to Rs.{max_loan:,}\n• Rate: {rate} p.a.\n• Processing: 2 hours\n\nWhat amount do you need?\n\nEnter amount in lakhs (e.g., 3 for ₹3 lakhs)",
                "suggestions": ['1', '3', '5', '8'],
                "agent": "LENDING_AGENT",
                "context": {"loanType": "personal", "step": "amount"}
            }
        elif 'car loan' in message_lower or message_lower == 'car loan':
            max_loan = income * 12
            if session_id:
                self.session_service.update_context(session_id, "conversation", {
                    "loanType": "vehicle", 
                    "step": "amount"
                })
            
            return {
                "status": "SUCCESS",
                "response": f"**Car Loan Application**\n\nDrive Your Dream Car:\n• Amount: Up to Rs.{max_loan:,}\n• Rate: 9.5% p.a.\n• LTV: 85%\n• Processing: Same day\n\nWhat loan amount do you need?",
                "suggestions": ['5', '10', '15', '20'],
                "agent": "LENDING_AGENT",
                "context": {"loanType": "vehicle", "step": "amount"}
            }
        elif 'business loan' in message_lower or message_lower == 'business loan':
            max_loan = income * 20
            if session_id:
                self.session_service.update_context(session_id, "conversation", {
                    "loanType": "business", 
                    "step": "amount"
                })
            
            return {
                "status": "SUCCESS",
                "response": f"**Business Loan Application**\n\nGrow Your Business:\n• Amount: Up to Rs.{max_loan:,}\n• Rate: 11.5% p.a.\n• Tenure: Up to 5 years\n• Collateral free options\n\nWhat loan amount do you need?",
                "suggestions": ['10', '25', '50', '100'],
                "agent": "LENDING_AGENT",
                "context": {"loanType": "business", "step": "amount"}
            }
        else:
            max_loan = income * 10
            rate = '10.5%' if credit_score > 750 else '12%'
            if session_id:
                self.session_service.update_context(session_id, "conversation", {
                    "step": "loan_selection"
                })
            return {
                "status": "SUCCESS",
                "response": f"**Loan Eligibility Analysis**\n\nYour Profile:\n• Income: Rs.{income:,}/month\n• Credit Score: {credit_score}\n• Max Eligible: Rs.{max_loan:,}\n• Rate: {rate} p.a.\n\nExcellent profile! Premium rates available.\n\nWhich loan do you need?",
                "suggestions": ['Personal Loan', 'Home Loan', 'Car Loan', 'Business Loan'],
                "agent": "LENDING_AGENT",
                "context": {"step": "loan_selection"}
            }
    
    def handle_verification_flow(self, message: str, user_context: dict, conversation_context: dict, session_id: str = None) -> dict:
        if any(word in message.lower() for word in ['upload', 'whatsapp', 'email', 'documents']):
            # Simulate document verification process
            if session_id:
                self.session_service.update_context(session_id, "conversation", {
                    "applicationId": conversation_context.get("applicationId", "APP123456"),
                    "step": "underwriting",
                    "verification_status": "completed"
                })
            
            return {
                "status": "SUCCESS",
                "response": "**Documents Uploaded Successfully!**\n\n**Verification Status:**\n• PAN Card: ✅ Verified\n• Aadhaar Card: ✅ Verified\n• Salary Slips: ✅ Verified\n• Bank Statements: ✅ Verified\n• Form 16: ✅ Verified\n\n**Next Step: Credit Assessment**\n\nOur underwriting team is now reviewing your application. This typically takes 2-4 hours.\n\nWould you like to proceed with credit assessment?",
                "suggestions": ['Proceed with assessment', 'Check status', 'Modify application', 'Talk to officer'],
                "agent": "UNDERWRITING_AGENT",
                "context": {"step": "underwriting"}
            }
        else:
            return {
                "status": "SUCCESS",
                "response": "**Document Verification Required**\n\n**Please upload the following documents:**\n• PAN Card\n• Aadhaar Card\n• Salary Slips (3 months)\n• Bank Statements (6 months)\n• Form 16\n\n**Upload Methods:**\n• WhatsApp: +91-9876543210\n• Email: docs@nbfc.com\n• Mobile App: Scan & Upload\n\nWhich method would you prefer?",
                "suggestions": ['WhatsApp upload', 'Email documents', 'Mobile app', 'Schedule pickup'],
                "agent": "VERIFICATION_AGENT",
                "context": {"step": "document_upload"}
            }
    
    def handle_underwriting_flow(self, message: str, user_context: dict, conversation_context: dict, session_id: str = None, session_data: dict = None) -> dict:
        if session_data is None:
            session_data = self.session_service.get_session(session_id) if session_id else {}
            
        if any(word in message.lower() for word in ['proceed', 'assessment', 'continue', 'yes']):
            # Move to cross-sell step first
            if session_id:
                self.session_service.update_context(session_id, "conversation", {
                    "applicationId": conversation_context.get("applicationId", "APP123456"),
                    "step": "cross_sell",
                    "underwriting_status": "approved"
                })
            
            loan_amount = self.get_loan_amount_from_session(session_data)
            income = user_context.get('income', 75000)
            
            # Calculate potential savings and profits
            monthly_emi = int(loan_amount * 0.031)  # Approx EMI
            insurance_premium = int(loan_amount * 0.002)  # 0.2% of loan amount
            sip_amount = min(5000, int(income * 0.1))  # 10% of income or max 5000
            
            total_savings = insurance_premium * 12 + sip_amount * 12 * 15  # 15 years SIP
            
            return {
                "status": "SUCCESS",
                "response": f"**🎉 LOAN PRE-APPROVED! 🎉**\n\n**MAXIMIZE YOUR BENEFITS**\n\n**Base Loan:**\n• Amount: ₹{loan_amount:,.0f}\n• Rate: 10.5% p.a.\n• EMI: ₹{monthly_emi:,}/month\n\n**💰 WEALTH PROTECTION COMBO**\n\n**Add Credit Shield Insurance:**\n• Premium: ₹{insurance_premium:,}/month\n• Coverage: Full loan amount\n• Rate Discount: 0.25%\n\n**Add SIP Investment:**\n• Monthly SIP: ₹{sip_amount:,}\n• Expected Returns: 12-15% p.a.\n• Rate Discount: 0.50%\n\n**TOTAL BENEFITS:**\n• New Rate: 9.75% p.a. (Save ₹{int(loan_amount * 0.0075/12):,}/month)\n• Wealth Creation: ₹{total_savings:,.0f} in 15 years\n• Complete Financial Protection\n\nChoose your package:",
                "suggestions": ['Loan + Insurance + SIP (Best Value)', 'Loan + Insurance Only', 'Loan Only', 'Need more details'],
                "agent": "CROSS_SELL_AGENT",
                "context": {"step": "cross_sell", "loan_amount": loan_amount}
            }
        elif any(word in message.lower() for word in ['best value', 'insurance', 'sip', 'combo']):
            # Handle cross-sell selection and move to sanction
            if session_id:
                package_type = "WEALTH_PROTECTION" if 'best' in message.lower() or 'sip' in message.lower() else "PROTECTION_ONLY"
                self.session_service.update_context(session_id, "conversation", {
                    "applicationId": conversation_context.get("applicationId", "APP123456"),
                    "step": "sanction",
                    "package_selected": package_type,
                    "underwriting_status": "approved"
                })
            
            loan_amount = self.get_loan_amount_from_session(session_data)
            loan_type = conversation_context.get("loanType", "personal")
            
            if 'best' in message.lower() or 'sip' in message.lower():
                rate = "9.75%"
                package = "Wealth Protection Combo"
                additional_products = "• Credit Protection Insurance\n• Mutual Fund SIP (₹3,000/month)"
            elif 'insurance' in message.lower():
                rate = "10.25%"
                package = "Protection Package"
                additional_products = "• Credit Protection Insurance"
            else:
                rate = "10.5%"
                package = "Basic Loan"
                additional_products = "• No additional products"
            
            rate_decimal = 0.0975 if '9.75' in rate else 0.1025 if '10.25' in rate else 0.105
            monthly_emi = int(loan_amount * rate_decimal/12 * (1 + rate_decimal/12)**36 / ((1 + rate_decimal/12)**36 - 1))
            
            sanction_url = "http://localhost:8000/api/v1/generate-pdf/APP123456?amount={}&tenure=36&rate=9.75&emi={}".format(int(loan_amount), int(monthly_emi))
            agreement_url = "http://localhost:8000/api/v1/download/agreement/APP123456?amount={}&tenure=36&rate=9.75&emi={}".format(int(loan_amount), int(monthly_emi))
            
            return {
                "status": "SUCCESS",
                "response": "**🎉 LOAN APPROVED! 🎉**\n\n**LOAN DETAILS:**\n• Amount: ₹{:,.0f}\n• Rate: {} p.a.\n• EMI: ₹{:,}/month\n• Tenure: 36 months\n\n**📄 DOWNLOAD YOUR DOCUMENTS:**\n\n{}\n\n{}\n\n**After downloading, proceed with e-signing.**".format(loan_amount, rate, monthly_emi, sanction_url, agreement_url),
                "suggestions": ['E-Sign Documents', 'Download Again', 'Proceed to Disbursal'],
                "agent": "SANCTION_AGENT",
                "context": {"step": "sanction_approved", "sanctioned_amount": loan_amount}
            }
        else:
            return {
                "status": "SUCCESS",
                "response": "**Credit Assessment in Progress**\n\n**Underwriting Status:**\n• Income verification: ✅ Completed\n• Credit score check: ✅ Completed\n• Bank statement analysis: ✅ Completed\n• Risk assessment: 🔄 In Progress\n\n**Estimated completion:** 2-4 hours\n\nWould you like to proceed with the assessment?",
                "suggestions": ['Proceed with assessment', 'Check detailed status', 'Modify application', 'Talk to underwriter'],
                "agent": "UNDERWRITING_AGENT",
                "context": {"step": "underwriting"}
            }
    
    def get_current_date(self) -> str:
        from datetime import datetime
        return datetime.now().strftime("%B %d, 2024")
    
    def get_next_month_date(self) -> str:
        from datetime import datetime, timedelta
        next_month = datetime.now() + timedelta(days=30)
        return next_month.strftime("%B %d, 2024")
    
    def handle_sanction_flow(self, message: str, user_context: dict, conversation_context: dict, session_id: str = None, session_data: dict = None) -> dict:
        if session_data is None:
            session_data = self.session_service.get_session(session_id) if session_id else {}
        
        message_lower = message.lower()
            
        if any(word in message_lower for word in ['e-sign', 'sign']) and conversation_context.get('step') == 'sanction_approved':
            loan_amount = self.get_loan_amount_from_session(session_data)
            package_type = conversation_context.get("package_selected", "BASIC")
            
            # Calculate bank's profit margins
            processing_fee = 2950  # Including GST
            doc_charges = 590  # Including GST
            insurance_commission = int(loan_amount * 0.0015) if package_type != "BASIC" else 0
            sip_commission = 1800 if "WEALTH" in package_type else 0  # Annual commission
            total_bank_profit = processing_fee + doc_charges + insurance_commission + sip_commission
            
            return {
                "status": "SUCCESS",
                "response": f"**📄 DOWNLOAD YOUR LOAN DOCUMENTS**\n\n**✅ All documents are ready!**\n\n---\n\n**📄 SANCTION LETTER**\nOfficial loan approval letter\nhttp://localhost:8000/api/v1/download/sanction/APP123456\n\n**📋 LOAN AGREEMENT**\nComplete terms and conditions\nhttp://localhost:8000/api/v1/download/agreement/APP123456\n\n---\n\n**LOAN SUMMARY:**\n• Amount: ₹{loan_amount:,.0f}\n• EMI: ₹{int(loan_amount * 0.031):,}/month\n• Tenure: 36 months\n• Rate: 9.75% p.a.\n\n**NEXT STEPS:**\n1. Click links above to download PDFs\n2. Review all documents\n3. E-sign the agreement\n4. Disbursal within 24 hours\n\n**Ready to proceed?**",
                "suggestions": ['E-Sign All Documents', 'Download Again', 'Talk to Officer', 'Proceed to Disbursal'],
                "agent": "DOCUMENTATION_AGENT",
                "context": {"step": "document_signing", "package_selected": package_type}
            }
        elif any(word in message_lower for word in ['proceed', 'disbursal', 'complete']):
            if session_id:
                self.session_service.update_context(session_id, "conversation", {
                    "applicationId": conversation_context.get("applicationId", "APP123456"),
                    "step": "loan_completed",
                    "flow_completed": True,
                    "signed": True
                })
            
            loan_amount = self.get_loan_amount_from_session(session_data)
            package_type = conversation_context.get("package_selected", "BASIC")
            
            # Calculate first EMI and setup details
            rate = 0.0975 if "WEALTH" in package_type else 0.1025 if "PROTECTION" in package_type else 0.105
            monthly_emi = int(loan_amount * rate/12 * (1 + rate/12)**36 / ((1 + rate/12)**36 - 1))
            
            return {
                "status": "SUCCESS",
                "response": f"**✅ LOAN DISBURSED!**\n\n**🎉 CONGRATULATIONS!**\n\n**Amount: ₹{loan_amount:,.0f}**\n**EMI: ₹{monthly_emi:,}/month**\n**Tenure: 36 months**\n\n**Thank you for choosing Tata Capital!**",
                "suggestions": ['⭐ Rate Experience', '🆕 New Application'],
                "agent": "COMPLETION_AGENT",
                "context": {"step": "loan_completed", "flow_completed": True}
            }
        else:
            # Default response for sanction approved state
            return {
                "status": "SUCCESS",
                "response": "**📄 DOCUMENTS READY FOR DOWNLOAD**\n\nYour loan has been approved!\n\nDocuments will download automatically.\n\nAfter downloading, click 'E-Sign Documents' to complete the process.",
                "suggestions": ['E-Sign Documents', 'Download Again', 'Proceed to Disbursal'],
                "agent": "SANCTION_AGENT",
                "context": {"step": "sanction_approved"}
            }
    
    def handle_servicing_chat(self, message: str, user_context: dict, conversation_context: dict = None) -> dict:
        return {
            "status": "SUCCESS",
            "response": "**Application Status Tracker**\n\n**Current Status:** Under Processing\n\n**Completed:**\n• Application submitted\n• Documents received\n• Initial verification\n\n**Pending:**\n• Credit verification (1-2 days)\n• Final approval (1 day)\n\n**Your Loan Officer:**\n• Priya Sharma: +91-9876543210\n\nNeed assistance?",
            "suggestions": ['Call loan officer', 'Check timeline', 'Upload documents', 'Raise query'],
            "agent": "SERVICING_AGENT",
            "context": {"step": "status_tracking"}
        }
    
    def handle_wealth_chat(self, message: str, user_context: dict) -> dict:
        income = user_context.get('income', 50000)
        suggested_sip = int(income * 0.1)
        return {
            "status": "SUCCESS",
            "response": f"**Wealth Management Services**\n\n**Investment Recommendations:**\n• Monthly SIP: Rs.{suggested_sip:,}\n• Portfolio Value: Rs.{suggested_sip * 24:,}\n• Expected Returns: 12-15% p.a.\n\n**Top Funds:**\n• Bluechip Equity: 15.4% returns\n• Hybrid Growth: 10.8% returns\n• Tax Saver: 13.2% returns\n\nWhich investment interests you?",
            "suggestions": [f'Start Rs.{suggested_sip:,} SIP', 'View all funds', 'Tax saving', 'Talk to advisor'],
            "agent": "WEALTH_AGENT",
            "context": {"step": "investment_selection"}
        }
    
    def handle_banking_chat(self, message: str, user_context: dict) -> dict:
        income = user_context.get('income', 75000)
        balance = int(income * 2.5)
        
        if 'balance' in message.lower():
            return {
                "status": "SUCCESS",
                "response": f"**Account Balance Summary**\n\n**Primary Savings Account:**\n• Available Balance: ₹{balance:,}\n• Account Number: ****1234\n• Last Updated: Today, 2:30 PM\n\n**Recent Transactions:**\n• Salary Credit: +₹{income:,}\n• EMI Debit: -₹8,500\n• UPI Payment: -₹2,300\n\n**Quick Actions:**",
                "suggestions": ['Transfer Money', 'Pay Bills', 'Download Statement', 'View All Transactions'],
                "agent": "BANKING_AGENT",
                "context": {"step": "account_balance"}
            }
        else:
            return {
                "status": "SUCCESS",
                "response": f"**Banking Services**\n\n**Account Summary:**\n• Savings: ₹{balance:,}\n• Current: ₹{int(balance * 0.15):,}\n• Credit Available: ₹{int(balance * 0.3):,}\n\nRecent: Salary ₹{income:,} credited\n\nWhat service do you need?",
                "suggestions": ['View Balance', 'Transfer Money', 'Pay Bills', 'Download Statement'],
                "agent": "BANKING_AGENT",
                "context": {"step": "banking_services"}
            }
    
    def handle_completion_flow(self, message: str, user_context: dict, conversation_context: dict, session_id: str = None) -> dict:
        # Handle E-Sign completion FIRST - HIGHEST PRIORITY
        if message.strip() == 'E-Sign All Documents':
            # Get loan amount from current context
            loan_amount = 1000000  # Default from session
            if conversation_context.get('loanAmount'):
                loan_amount = conversation_context['loanAmount']
            elif session_id:
                session_data = self.session_service.get_session(session_id)
                loan_amount = self.get_loan_amount_from_session(session_data)
            
            package_type = conversation_context.get("package_selected", "WEALTH_PROTECTION")
            
            # Calculate EMI
            rate = 0.0975 if "WEALTH" in package_type else 0.1025 if "PROTECTION" in package_type else 0.105
            monthly_emi = int(loan_amount * rate/12 * (1 + rate/12)**36 / ((1 + rate/12)**36 - 1))
            
            # Update session to completed state
            if session_id:
                self.session_service.update_context(session_id, "conversation", {
                    "step": "loan_completed",
                    "flow_completed": True,
                    "loan_disbursed": True
                })
            
            return {
                "status": "SUCCESS",
                "response": f"**✅ LOAN DISBURSED SUCCESSFULLY!**\n\n**🎉 CONGRATULATIONS! 🎉**\n\n**DISBURSAL CONFIRMATION:**\n• Loan Amount: ₹{loan_amount:,.0f}\n• Account Credited: HDFC Bank ****1234\n• Reference: TCFS{self.get_current_date().replace(' ', '').replace(',', '')}001\n• Status: COMPLETED\n\n**LOAN DETAILS:**\n• Monthly EMI: ₹{monthly_emi:,}\n• First EMI: {self.get_next_month_date()}\n• Tenure: 36 months\n• Rate: {rate*100:.2f}% p.a.\n\n**📱 WELCOME TO TATA CAPITAL FAMILY!**\n\n**What would you like to do next?**",
                "suggestions": ['⭐ Rate Experience', '🏦 Other Services', '📞 Help Desk', '🆕 New Application'],
                "agent": "COMPLETION_AGENT",
                "context": {"step": "loan_completed", "flow_completed": True}
            }
        
        # Clear conversation context to prevent loops
        if session_id and not conversation_context.get("flow_completed"):
            self.session_service.update_context(session_id, "conversation", {
                "step": "completed",
                "flow_completed": True
            })
        
        if any(word in message.lower() for word in ['rate', 'experience', 'star']):
            return {
                "status": "SUCCESS",
                "response": "**⭐ RATE YOUR EXPERIENCE**\n\n**How was your loan experience with us?**\n\nYour feedback helps us improve our services.\n\n**Rate us on:**\n• Application Process\n• Document Verification\n• Approval Speed\n• Customer Service\n• Overall Experience\n\nThank you for choosing Tata Capital!",
                "suggestions": ['⭐⭐⭐⭐⭐ Excellent', '⭐⭐⭐⭐ Good', '⭐⭐⭐ Average', '🏦 Other Services'],
                "agent": "FEEDBACK_AGENT",
                "context": {"step": "rating_completed", "flow_completed": True}
            }
        elif any(word in message.lower() for word in ['services', 'other', 'more']):
            return {
                "status": "SUCCESS",
                "response": "**🏦 EXPLORE OTHER SERVICES**\n\n**Available Services:**\n\n**💳 CREDIT CARDS**\n• Lifetime Free Cards\n• Cashback & Rewards\n• Instant Approval\n\n**🏠 HOME LOANS**\n• Lowest Interest Rates\n• Quick Processing\n• PMAY Subsidy\n\n**💰 INVESTMENTS**\n• Mutual Funds\n• Fixed Deposits\n• Insurance Plans\n\n**🚗 VEHICLE LOANS**\n• Car & Two-Wheeler\n• Used Vehicle Finance\n• Instant Approval\n\nWhich service interests you?",
                "suggestions": ['💳 Credit Cards', '🏠 Home Loans', '💰 Investments', '🌐 New Application'],
                "agent": "SERVICES_AGENT",
                "context": {"step": "other_services"}
            }
        elif any(word in message.lower() for word in ['help', 'desk', 'support', 'assistance']):
            return {
                "status": "SUCCESS",
                "response": "**📞 HELP DESK - 24/7 SUPPORT**\n\n**How can we assist you today?**\n\n**📄 LOAN SERVICES**\n• EMI Payment Issues\n• Statement Download\n• Prepayment Queries\n• Account Information\n\n**📞 CONTACT OPTIONS**\n• Customer Care: 1800-209-8800\n• WhatsApp: +91-9876543210\n• Email: support@tatacapital.com\n• Live Chat: Available 24/7\n\n**📍 BRANCH LOCATOR**\n• Find Nearest Branch\n• Book Appointment\n• Video Call Support\n\n**⚡ EMERGENCY SUPPORT**\n• Lost Card Blocking\n• Fraud Reporting\n• Urgent Assistance\n\nSelect your query type:",
                "suggestions": ['💵 EMI Queries', '📄 Statements', '📞 Call Support', '🌐 New Application'],
                "agent": "HELP_DESK_AGENT",
                "context": {"step": "help_desk"}
            }
        elif any(word in message.lower() for word in ['excellent', 'good', 'average']):
            rating = 'Excellent' if 'excellent' in message.lower() else 'Good' if 'good' in message.lower() else 'Average'
            # Clear session to start fresh
            if session_id:
                self.session_service.clear_context(session_id)
            return {
                "status": "SUCCESS",
                "response": f"**🙏 THANK YOU FOR YOUR FEEDBACK!**\n\n**Rating Received: {rating}**\n\nYour feedback has been recorded and will help us improve our services.\n\n**🎁 SPECIAL OFFERS FOR YOU:**\n• Refer friends and earn ₹1,000\n• Credit card with lifetime free membership\n• Investment plans with bonus returns\n\n**Stay connected with us:**\n• Download our mobile app\n• Follow us on social media\n• Subscribe to newsletters\n\n**Thank you for choosing Tata Capital!**\n\n**How can I help you today?**",
                "suggestions": ['🏦 Other Services', '📱 Download App', '📞 Help Desk', '🌐 New Application'],
                "agent": "MASTER_AGENT",
                "context": {"step": "main_menu", "flow_completed": True}
            }
        else:
            # If no specific action, show completion options
            return {
                "status": "SUCCESS",
                "response": "**🎉 LOAN PROCESS COMPLETED!**\n\n**What would you like to do next?**\n\n• Rate your experience\n• Explore other services\n• Contact help desk\n• Start new application\n\nWe're here to help with all your financial needs!",
                "suggestions": ['⭐ Rate Experience', '🏦 Other Services', '📞 Help Desk', '🌐 New Application'],
                "agent": "COMPLETION_AGENT",
                "context": {"step": "completion_menu", "flow_completed": True}
            }
    
    def handle_general_chat(self, message: str, user_context: dict) -> dict:
        name = user_context.get('name', 'Customer')
        return {
            "status": "SUCCESS",
            "response": f"**Hello {name}!**\n\nI'm your NBFC Multi-Agent assistant. I can help you with:\n\n**Loans & Credit**\n• Personal, Home, Car loans\n• Eligibility & EMI calculations\n\n**Banking Services**\n• Account balance & transactions\n• Fund transfers & payments\n\n**Investments**\n• Mutual funds & SIPs\n\nWhat would you like to explore?",
            "suggestions": ['Check loan eligibility', 'View account balance', 'Investment options', 'Calculate EMI'],
            "agent": "MASTER_AGENT",
            "context": {"step": "main_menu"}
        }