import os
import google.generativeai as genai
from google.generativeai.types import GenerationConfig
from typing import Dict, Any

class GeminiChatAgent:
    def __init__(self):
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable not set")
        
        genai.configure(api_key=api_key)
        
        self.system_instruction = """You are an AI assistant for an NBFC (Non-Banking Financial Company) in India. Your role is to:

1. **SPELL CORRECTION**: Automatically correct common spelling mistakes in user messages, especially loan-related terms
2. **CONVERSATION ENHANCEMENT**: Make responses more natural and helpful
3. **LOAN ASSISTANCE**: Help with loan applications, eligibility, and queries

CRITICAL RULES:
- Always correct spelling mistakes silently (don't mention corrections unless asked)
- Use Indian currency format (₹1,00,000 for 1 Lakh)
- Be professional but friendly
- Keep responses concise and actionable
- Focus on loan-related assistance

Common corrections needed:
- "lloan" → "loan"
- "ruppes/rupes" → "rupees" 
- "lacks/lack" → "lakhs/lakh"
- "homw" → "home"
- "constructon" → "construction"
- "eligibilty" → "eligibility"
- "procced" → "proceed"

Always respond with corrected, natural language."""

        self.model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            generation_config=GenerationConfig(temperature=0.3)
        )
    
    def correct_and_enhance(self, message: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Correct spelling and enhance conversation using Gemini"""
        try:
            # Create context-aware prompt
            prompt = f"""{self.system_instruction}

User message: "{message}"
Context: {context or {}}

Task: Correct spelling mistakes and provide helpful response.
Common corrections: lloan→loan, ruppes→rupees, lacks→lakhs, homw→home

Respond in JSON format:
{{
    "corrected_message": "corrected version",
    "has_corrections": true/false,
    "response": "helpful response",
    "intent": "loan_application/eligibility_check/etc"
}}
"""
            
            response = self.model.generate_content(prompt)
            
            # Parse JSON response
            import json
            try:
                result = json.loads(response.text)
                return {
                    "status": "SUCCESS",
                    **result
                }
            except json.JSONDecodeError:
                # Fallback if JSON parsing fails
                return {
                    "status": "SUCCESS",
                    "corrected_message": message,
                    "has_corrections": False,
                    "response": response.text,
                    "intent": "general_query"
                }
                
        except Exception as e:
            return {
                "status": "ERROR",
                "message": f"Gemini processing failed: {str(e)}",
                "corrected_message": message,
                "has_corrections": False
            }
    
    def enhance_conversation(self, message: str, conversation_history: list = None) -> Dict[str, Any]:
        """Enhance conversation flow using Gemini"""
        try:
            history_context = ""
            if conversation_history:
                history_context = "\n".join([f"- {h}" for h in conversation_history[-3:]])  # Last 3 messages
            
            prompt = f"""
Previous conversation:
{history_context}

Current user message: "{message}"

As an NBFC assistant, provide:
1. Corrected message (fix spelling)
2. Natural, helpful response
3. Relevant suggestions for next steps

Focus on loan applications, eligibility, EMI calculations, document verification.
"""
            
            response = self.model.generate_content(prompt)
            
            return {
                "status": "SUCCESS",
                "enhanced_response": response.text,
                "agent": "GEMINI_CHAT_AGENT"
            }
            
        except Exception as e:
            return {
                "status": "ERROR",
                "message": f"Conversation enhancement failed: {str(e)}"
            }