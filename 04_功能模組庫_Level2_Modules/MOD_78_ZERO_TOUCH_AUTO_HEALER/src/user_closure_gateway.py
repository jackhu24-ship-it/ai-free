"""
User Closure Gateway
Rule 280: Victim-First Alpha & Omega Closed-Loop Invariant
"""

from typing import Dict, Any


class UserClosureGateway:
    """
    Handles user-driven closure via:
    1. In-App thumbs up from the affected user.
    2. Outbound voice phone call verification (Twilio + ElevenLabs Scribe STT).
       Requires unambiguous affirmative ("Yes"). Hesitation or negative keeps ticket OPEN.
    """

    AFFIRMATIVE_KEYWORDS = ["yes", "yeah", "fixed", "it works", "all good", "correct", "是", "修好了", "正常了"]
    HESITANT_KEYWORDS = ["not sure", "maybe", "still weird", "doesn't work", "no", "不確定", "怪怪的", "還是一樣", "沒有"]

    def __init__(self):
        pass

    def evaluate_in_app_closure(self, user_action: str) -> Dict[str, Any]:
        """
        Evaluates in-app user feedback.
        """
        if user_action.upper() in ["THUMBS_UP", "APPROVE", "CONFIRMED"]:
            return {
                "closure_status": "CLOSED",
                "method": "IN_APP_THUMBS_UP",
                "verified_by_user": True,
                "message": "Affected user verified fix and pressed Thumbs Up. Ticket successfully closed."
            }
        else:
            return {
                "closure_status": "REOPENED",
                "method": "IN_APP_THUMBS_DOWN",
                "verified_by_user": False,
                "message": "User indicated issue is not resolved. Ticket reopened and returned to Surgery."
            }

    def evaluate_voice_call_closure(self, voice_transcript: str) -> Dict[str, Any]:
        """
        Evaluates outbound voice call STT transcript.
        Unambiguous 'Yes' closes ticket; hesitation leaves it open.
        """
        text = voice_transcript.lower().strip()
        
        # Check hesitation and affirmative using word boundaries for alphabetic tokens
        import re
        has_hesitation = any(
            bool(re.search(r'\b' + re.escape(h) + r'\b', text, re.IGNORECASE)) if h.isascii() and h.isalpha()
            else (h in text)
            for h in self.HESITANT_KEYWORDS
        )
        has_affirmative = any(
            bool(re.search(r'\b' + re.escape(a) + r'\b', text, re.IGNORECASE)) if a.isascii() and a.isalpha()
            else (a in text)
            for a in self.AFFIRMATIVE_KEYWORDS
        )

        if has_affirmative and not has_hesitation:
            return {
                "closure_status": "CLOSED",
                "method": "TWILIO_VOICE_OUTBOUND",
                "verified_by_user": True,
                "transcript": voice_transcript,
                "message": "User explicitly confirmed 'Yes'. Ticket legally closed."
            }
        else:
            return {
                "closure_status": "OPEN",
                "method": "TWILIO_VOICE_OUTBOUND",
                "verified_by_user": False,
                "transcript": voice_transcript,
                "message": "User tone was hesitant or negative. Ticket kept OPEN and rolled back for re-investigation."
            }
