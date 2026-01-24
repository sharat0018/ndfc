import re
from typing import Dict, Any

class SpellCorrectionAgent:
    def __init__(self):
        # Common loan-related corrections
        self.corrections = {
            # Amount corrections
            'lloan': 'loan',
            'llon': 'loan', 
            'ruppes': 'rupees',
            'rupes': 'rupees',
            'lacks': 'lakhs',
            'lack': 'lakh',
            'crores': 'crore',
            
            # Purpose corrections
            'homw': 'home',
            'hom': 'home',
            'constructon': 'construction',
            'rennovation': 'renovation',
            'renovaton': 'renovation',
            'medcial': 'medical',
            'medicl': 'medical',
            'educaton': 'education',
            'bussiness': 'business',
            'busines': 'business',
            
            # Common words
            'eligibilty': 'eligibility',
            'eligibity': 'eligibility',
            'applciation': 'application',
            'aplicaton': 'application',
            'documnet': 'document',
            'documnets': 'documents',
            'verfication': 'verification',
            'verifcation': 'verification',
            'procced': 'proceed',
            'proces': 'process',
            'intrested': 'interested',
            'intrest': 'interest',
            'emi': 'EMI',
            'kyc': 'KYC',
            
            # Numbers
            '1': 'one',
            '2': 'two', 
            '3': 'three',
            '4': 'four',
            '5': 'five',
            '10': 'ten',
            '15': 'fifteen',
            '20': 'twenty',
            '25': 'twenty five',
            '30': 'thirty'
        }
        
        # Loan amount patterns
        self.amount_patterns = [
            (r'(\d+)\s*lacks?', r'\1 lakhs'),
            (r'(\d+)\s*crores?', r'\1 crore'),
            (r'ruppes', 'rupees'),
            (r'rupes', 'rupees')
        ]
    
    def correct_message(self, message: str) -> Dict[str, Any]:
        """Correct spelling mistakes in user message"""
        original_message = message
        corrected_message = message.lower()
        corrections_made = []
        
        # Apply word-level corrections
        words = corrected_message.split()
        corrected_words = []
        
        for word in words:
            # Remove punctuation for matching
            clean_word = re.sub(r'[^\w]', '', word)
            if clean_word in self.corrections:
                corrected_word = word.replace(clean_word, self.corrections[clean_word])
                corrected_words.append(corrected_word)
                corrections_made.append(f"{clean_word} → {self.corrections[clean_word]}")
            else:
                corrected_words.append(word)
        
        corrected_message = ' '.join(corrected_words)
        
        # Apply pattern-based corrections
        for pattern, replacement in self.amount_patterns:
            if re.search(pattern, corrected_message):
                old_text = corrected_message
                corrected_message = re.sub(pattern, replacement, corrected_message)
                if old_text != corrected_message:
                    corrections_made.append(f"Amount format corrected")
        
        # Capitalize first letter
        if corrected_message:
            corrected_message = corrected_message[0].upper() + corrected_message[1:]
        
        return {
            "original_message": original_message,
            "corrected_message": corrected_message,
            "corrections_made": corrections_made,
            "has_corrections": len(corrections_made) > 0
        }
    
    def suggest_corrections(self, message: str) -> Dict[str, Any]:
        """Suggest corrections without auto-applying"""
        result = self.correct_message(message)
        
        if result["has_corrections"]:
            return {
                "status": "CORRECTIONS_SUGGESTED",
                "original": result["original_message"],
                "suggested": result["corrected_message"],
                "corrections": result["corrections_made"]
            }
        else:
            return {
                "status": "NO_CORRECTIONS_NEEDED",
                "message": message
            }