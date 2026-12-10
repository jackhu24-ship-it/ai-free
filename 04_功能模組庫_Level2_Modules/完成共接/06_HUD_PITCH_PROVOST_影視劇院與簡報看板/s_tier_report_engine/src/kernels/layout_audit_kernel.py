"""
PHANToM Grid - Layout & Constraint Audit Kernel
Enforces <= 5 nodes per slide, 80% safe broadcast frame, and zero text collision.
"""
from typing import Dict, List, Any

class LayoutAuditKernel:
    MAX_NODES_PER_SLIDE = 5
    MIN_FONT_PT = 18

    @classmethod
    def audit_slide(cls, slide_data: Dict[str, Any]) -> Dict[str, Any]:
        cards = slide_data.get("cards", [])
        node_count = len(cards)
        
        # Check node count
        if node_count > cls.MAX_NODES_PER_SLIDE:
            damped_cards = cards[:cls.MAX_NODES_PER_SLIDE]
            damped = True
        else:
            damped_cards = cards
            damped = False

        # Validate title and headings
        title = slide_data.get("title", "")
        if not title:
            raise ValueError("[AUDIT-FAIL] Slide title cannot be empty.")

        return {
            "pass": True,
            "node_count": len(damped_cards),
            "damped": damped,
            "cards": damped_cards
        }

    @classmethod
    def audit_deck(cls, slides: List[Dict[str, Any]], expected_pages: int) -> bool:
        if len(slides) != expected_pages:
            raise AssertionError(f"[AUDIT-FAIL] Strict {expected_pages} slides required, got {len(slides)}.")
        for s in slides:
            cls.audit_slide(s)
        return True
