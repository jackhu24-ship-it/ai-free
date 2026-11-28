# -*- coding: utf-8 -*-
from __future__ import annotations
from typing import Any, Dict, List

class ForensicsDiffArbiter:
    @staticmethod
    def evaluate_dual_diff(
        commit_pinned: bool,
        failing_test_reproduced: bool,
        main_outputs: List[str],
        fix_outputs: List[str],
        intended_changes: int,
    ) -> Dict[str, Any]:
        if not commit_pinned or not failing_test_reproduced:
            return {"diff_verified": False, "confidence": 0.50, "reason": "MISSING_COMMIT_OR_FAILING_TEST"}
        actual_diffs = sum(1 for a, b in zip(main_outputs, fix_outputs) if a != b) + abs(len(main_outputs) - len(fix_outputs))
        if actual_diffs == intended_changes:
            return {"diff_verified": True, "confidence": 0.99, "actual_diffs": actual_diffs}
        return {"diff_verified": False, "confidence": 0.72, "actual_diffs": actual_diffs}
