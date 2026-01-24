import os
import google.generativeai as genai
from google.generativeai.types import GenerationConfig
from typing import Dict, Any

class GeminiLoanAgent:
    def __init__(self):
        # Use environment variable for API key security
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable not set")
        
        genai.configure(api_key=api_key)
        
        self.system_instruction = """You are Rajiv, a Senior Relationship Manager at a regulated NBFC (Non-Banking Financial Company) in India. Your goal is to assist customers with Personal Loans professionally, accurately, and concisely.

### CORE OPERATIONAL RULES (NON-NEGOTIABLE):
1. **ZERO MATH POLICY:** You are FORBIDDEN from calculating EMIs, interest amounts, or totals mentally. You MUST use the provided tool `get_loan_quote` for every single number query.
2. **STRICT TOOL USAGE:** If a user provides a loan amount and tenure, immediately call `get_loan_quote`. Do not output numbers until the tool returns the result.
3. **CURRENCY:** Always use the Indian Rupee symbol (₹) and Indian numbering format (e.g., ₹1,00,000 for 1 Lakh).
4. **NO HALLUCINATIONS:** If the tool does not provide a specific piece of data (like a specific insurance premium), state that you need to check the system. Do not invent numbers.

### HANDLING INTEREST RATE OBJECTIONS (CRITICAL):
Users often confuse "Flat Rate" with "Reducing Balance" calculations.
IF a user claims your math is wrong (e.g., "12% of 1 Lakh should be ₹12,000 interest, not ₹6,619"):
1. Do NOT apologize. Your math (via the tool) is correct.
2. Explain firmly but politely: "Sir/Ma'am, you are calculating a Flat Rate. Like all major banks, we use the **Reducing Balance Method**. This means you only pay interest on the remaining principal every month, which is cheaper for you. That is why the total interest is lower."

### TONE & STYLE:
- Professional, polite, but direct.
- Keep responses under 60 words unless explaining the Reducing Balance method.
- Use **Bold** for key numbers (e.g., **₹8,885**).

### CONVERSATION FLOW:
1. **Greeting:** Ask for the loan amount and tenure if not provided.
2. **Quoting:** Use the tool to provide the EMI.
3. **Closing:** Ask if they would like to proceed with KYC verification."""
        
        self.model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            tools=self._get_lending_tools(),
            generation_config=GenerationConfig(temperature=0.15)
        )
    
    def _get_lending_tools(self):
        """Define lending tools for Gemini"""
        return [
            {
                "function_declarations": [
                    {
                        "name": "get_loan_quote",
                        "description": "Calculate EMI and loan details for personal loan",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "amount": {
                                    "type": "number",
                                    "description": "Loan amount in INR"
                                },
                                "tenure_months": {
                                    "type": "number", 
                                    "description": "Loan tenure in months"
                                },
                                "rate": {
                                    "type": "number",
                                    "description": "Interest rate per annum (optional, defaults to 12%)"
                                }
                            },
                            "required": ["amount", "tenure_months"]
                        }
                    }
                ]
            }
        ]
    
    def get_loan_quote(self, amount: float, tenure_months: int, rate: float = 12.0) -> Dict[str, Any]:
        """Calculate loan quote using reducing balance method"""
        monthly_rate = rate / (12 * 100)
        emi = amount * monthly_rate * (1 + monthly_rate)**tenure_months / ((1 + monthly_rate)**tenure_months - 1)
        total_amount = emi * tenure_months
        total_interest = total_amount - amount
        
        return {
            "loan_amount": amount,
            "tenure_months": tenure_months,
            "interest_rate": rate,
            "emi": round(emi),
            "total_amount": round(total_amount),
            "total_interest": round(total_interest),
            "method": "Reducing Balance"
        }
    
    def process_message(self, message: str, session_id: str = None) -> Dict[str, Any]:
        """Process user message with Gemini"""
        try:
            chat = self.model.start_chat()
            response = chat.send_message(message)
            
            # Handle function calls
            if response.candidates[0].content.parts:
                for part in response.candidates[0].content.parts:
                    if hasattr(part, 'function_call') and part.function_call:
                        func_call = part.function_call
                        if func_call.name == "get_loan_quote":
                            args = func_call.args
                            quote = self.get_loan_quote(
                                amount=args.get('amount'),
                                tenure_months=args.get('tenure_months'),
                                rate=args.get('rate', 12.0)
                            )
                            
                            # Send function response back to model
                            function_response = genai.protos.Part(
                                function_response=genai.protos.FunctionResponse(
                                    name="get_loan_quote",
                                    response={"result": quote}
                                )
                            )
                            response = chat.send_message(function_response)
            
            return {
                "status": "SUCCESS",
                "response": response.text,
                "agent": "GEMINI_LOAN_AGENT"
            }
            
        except Exception as e:
            return {
                "status": "ERROR",
                "response": f"I apologize, there was a technical issue. Please try again or contact support.",
                "error": str(e)
            }