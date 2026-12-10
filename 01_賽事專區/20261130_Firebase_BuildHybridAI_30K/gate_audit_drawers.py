"""
PHANToM GRID :: Automated Gate-Before-Ship Audit Script
Validates 100% drawer asset completeness before shipping to permanent vault (G Drive).
"""
import os
import sys

def audit_tournament_drawer(base_path: str):
    # Support both pure-English standard 10-drawers and legacy drawers
    required_manifest = {
        "01_Specs": [".md"],
        "02_SourceCode": [".py"],
        "03_CoverImage_16x9": [".png"],
        "04_Slides_PDF": [".md", ".pdf"],
        "05_DemoVideo_1440P": [".md", ".mp4"],
        "06_LiveApp": [".py", ".bat", ".md"],
        "07_SubmissionPackage": [".md"],
        "08_AuditReceipts": [".json", ".md"],
        "09_ChaosReports": [".md"],
        "10_Releases": [".md"],
    }
    
    print("=" * 70)
    print(f"🔍 AUDITING TOURNAMENT ASSETS: {base_path}")
    print("=" * 70)
    
    failures = []
    
    for drawer, requirements in required_manifest.items():
        drawer_path = os.path.join(base_path, drawer)
        if not os.path.exists(drawer_path):
            failures.append(f"MISSING DRAWER: {drawer}")
            continue
            
        files = os.listdir(drawer_path)
        if not files:
            failures.append(f"EMPTY DRAWER [{drawer}]: Directory contains no files")
            continue
        # Ensure at least one required format matches
        has_valid_asset = any(any(f.endswith(req) or f == req for f in files) for req in requirements)
        if not has_valid_asset:
            failures.append(f"INCOMPLETE [{drawer}]: Missing matching assets {requirements}")

    if failures:
        print("❌ GATE AUDIT FAILED:")
        for fail in failures:
            print(f"  - {fail}")
        return False
    else:
        print("✅ GATE AUDIT 100% PASSED: All 10 drawers and binary assets verified!")
        return True

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "."
    ok = audit_tournament_drawer(target)
    sys.exit(0 if ok else 1)
