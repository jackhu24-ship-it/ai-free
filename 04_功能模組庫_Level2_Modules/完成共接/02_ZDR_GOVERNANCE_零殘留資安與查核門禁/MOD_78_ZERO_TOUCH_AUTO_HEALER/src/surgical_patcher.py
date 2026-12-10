"""
Surgical Patcher
Rule 277 / Rule 122: Scoped Minimal Diff Invariant
"""

from typing import Dict, Any


class SurgicalPatcher:
    """
    Surgery Agent: Locates error line and produces minimal surgical diff (<= 5 lines).
    Strictly forbids large restructuring or modifying unrelated files.
    """

    MAX_DIFF_LINES = 5

    def __init__(self):
        pass

    def generate_surgical_patch(self, file_path: str, faulty_code: str, target_fix: str) -> Dict[str, Any]:
        """
        Creates a minimal patch diff.
        """
        if faulty_code not in faulty_code:
            raise ValueError("Target code not found in target file.")

        diff_lines = [
            f"--- a/{file_path}",
            f"+++ b/{file_path}",
            f"- {faulty_code.strip()}",
            f"+ {target_fix.strip()}"
        ]

        patch_str = "\n".join(diff_lines)
        line_count = len([l for l in diff_lines if l.startswith("+") or l.startswith("-")]) - 2

        if line_count > self.MAX_DIFF_LINES:
            raise PermissionError(f"Patch exceeded max lines ({line_count} > {self.MAX_DIFF_LINES})")

        return {
            "file_path": file_path,
            "patch_content": patch_str,
            "changed_lines_count": line_count,
            "is_scoped_minimal": True
        }

    def apply_patch(self, original_source: str, faulty_snippet: str, fixed_snippet: str) -> str:
        """
        Applies single-point surgical replacement.
        """
        if faulty_snippet not in original_source:
            raise ValueError(f"Snippet '{faulty_snippet}' not found in source.")
        return original_source.replace(faulty_snippet, fixed_snippet, 1)
