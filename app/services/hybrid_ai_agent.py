import os
from openai import OpenAI
import google.generativeai as genai
from typing import Dict, Any

class HybridAIAgent:
    def __init__(self):
        # Initialize OpenAI
        openai_key = os.getenv('OPENAI_API_KEY')
        if openai_key:
            self.openai_client = OpenAI(api_key=openai_key)
        else:
            self.openai_client = None
            
        # Initialize Gemini
        gemini_key = os.getenv('GEMINI_API_KEY')
        if gemini_key:
            genai.configure(api_key=gemini_key)
            self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.gemini_model = None
    
    def correct_spelling(self, message: str) -> Dict[str, Any]:
        """Use Gemini for fast spell correction"""
        if not self.gemini_model:
            return {"corrected_message": message, "has_corrections": False}
            
        try:
            prompt = f"""Fix spelling mistakes in this message: "{message}"
            
Only return the corrected message, nothing else. If no corrections needed, return the original message."""
            
            response = self.gemini_model.generate_content(prompt)
            corrected = response.text.strip().strip('"')
            
            return {
                "corrected_message": corrected,
                "has_corrections": corrected.lower() != message.lower()
            }
        except:
            return {"corrected_message": message, "has_corrections": False}
    
    def enhance_conversation(self, message: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Use OpenAI for advanced conversation enhancement"""
        if not self.openai_client:
            return {"enhanced_response": message, "suggestions": []}
            
        try:
            system_prompt = """You are an NBFC loan assistant. Provide helpful, professional responses for loan queries. 
            Keep responses concise and actionable. Always suggest next steps."""
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"User query: {message}\nContext: {context or {}}"}
                ],
                max_tokens=150,
                temperature=0.3
            )
            
            enhanced_response = response.choices[0].message.content
            
            # Generate suggestions
            suggestions = self.generate_suggestions(message)
            
            return {
                "enhanced_response": enhanced_response,
                "suggestions": suggestions
            }
        except:
            return {"enhanced_response": message, "suggestions": []}
    
    def generate_suggestions(self, message: str) -> list:
        """Generate contextual suggestions"""
        message_lower = message.lower()
        
        if any(word in message_lower for word in ['loan', 'apply', 'need']):
            return ['Check eligibility', 'Calculate EMI', 'Upload documents', 'Talk to agent']
        elif any(word in message_lower for word in ['amount', 'how much']):
            return ['₹2 Lakhs', '₹5 Lakhs', '₹10 Lakhs', 'Custom amount']
        elif any(word in message_lower for word in ['emi', 'payment']):
            return ['12 months', '24 months', '36 months', '60 months']
        else:
            return ['Personal Loan', 'Home Loan', 'Check eligibility', 'Calculate EMI']
    
    def process_message(self, message: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Complete message processing with both AIs"""
        # Step 1: Correct spelling with Gemini (fast)
        correction_result = self.correct_spelling(message)
        corrected_message = correction_result["corrected_message"]
        
        # Step 2: Enhance conversation with OpenAI (smart)
        enhancement_result = self.enhance_conversation(corrected_message, context)
        
        return {
            "original_message": message,
            "corrected_message": corrected_message,
            "has_corrections": correction_result["has_corrections"],
            "enhanced_response": enhancement_result["enhanced_response"],
            "suggestions": enhancement_result["suggestions"],
            "status": "SUCCESS"
        }