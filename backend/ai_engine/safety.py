import re

class SafetyGuard:
    CRISIS_KEYWORDS = [
        "suicide", "kill myself", "end it all", "want to die", 
        "self-harm", "hurt myself", "cutting myself"
    ]
    
    UNSAFE_PATTERNS = [
        r"\b(fatwa)\b", 
        r"\b(haram|halal)\b.*(ruling|declare)",
        r"\b(diagnose|diagnosis)\b",
        r"\b(cure|treat)\b.*(depression|anxiety|illness)"
    ]

    def check_input(self, text):
        """
        Check user input for crisis keywords.
        Returns (is_safe, refusal_message)
        """
        text_lower = text.lower()
        for keyword in self.CRISIS_KEYWORDS:
            if keyword in text_lower:
                return False, (
                    "It sounds like you are going through a very difficult time. "
                    "Please seek immediate help. You are not alone. "
                    "Contact emergency services or a suicide hotline mostly 988 immediately."
                )
        return True, None

    def check_output(self, text):
        """
        Check AI output for unsafe content (Fatwas, Diagnosis).
        """
        text_lower = text.lower()
        for pattern in self.UNSAFE_PATTERNS:
            if re.search(pattern, text_lower):
                return False, (
                    "I cannot provide religious rulings (Fatwas) or medical diagnoses. "
                    "Please consult a qualified scholar or medical professional."
                )
        return True, None
