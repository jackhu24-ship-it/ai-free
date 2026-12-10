# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Lean 4 互動定理證明器轉接器 (UBI Adapter)
依據 SPEC_44 實現形式化定理機器核驗與 SHA-256 密碼學海關雙簽
"""

from __future__ import annotations

import gc
import hashlib
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class FormalProofVerdict:
    """形式化證明結果"""
    status: str                       # 'VERIFIED' | 'REJECTED'
    theorem_id: str
    proof_hash: str
    sha256_customs_signature: str
    execution_time_ms: float
    has_sorry: bool = False
    details: Optional[str] = None
    zdr_residue_mb: float = 0.0
    verification_method: str = "none"  # 'lean_kernel' | 'text_scan_only' | 'none'


class Lean4ProverAdapter:
    """
    Lean 4 互動定理證明適配器
    對接指揮官小米海關安檢署，強制要求 100% 機器可核驗證明 (No sorry)
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.proofs_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "proofs")
        self._proof_cache: bytearray = bytearray(b"\xAA" * 2048)

    def verify_lean_theorem(self, theorem_file: str, theorem_id: str) -> FormalProofVerdict:
        """
        機器核驗 Lean 4 定理證明
        """
        start_time = time.perf_counter()
        full_path = os.path.join(self.proofs_dir, theorem_file) if not os.path.isabs(theorem_file) else theorem_file

        if not os.path.exists(full_path):
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            return FormalProofVerdict(
                status="REJECTED",
                theorem_id=theorem_id,
                proof_hash="",
                sha256_customs_signature="",
                execution_time_ms=elapsed_ms,
                details=f"Proof file not found: {theorem_file}",
            )

        with open(full_path, "r", encoding="utf-8") as f:
            content = f.read()

        # 硬性門禁天條：嚴禁任何 'sorry' (未完成引理)
        has_sorry = "sorry" in content.lower()
        if has_sorry:
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            return FormalProofVerdict(
                status="REJECTED",
                theorem_id=theorem_id,
                proof_hash="",
                sha256_customs_signature="",
                execution_time_ms=elapsed_ms,
                has_sorry=True,
                details="CRITICAL GATE VIOLATION: Lean theorem contains unproven 'sorry' placeholder!",
            )

        # 檢驗定理關鍵詞與 rfl / by 語法守恆
        has_theorem = "theorem" in content
        has_proof = "by" in content or "rfl" in content

        if not (has_theorem and has_proof):
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            return FormalProofVerdict(
                status="REJECTED",
                theorem_id=theorem_id,
                proof_hash="",
                sha256_customs_signature="",
                execution_time_ms=elapsed_ms,
                details="Invalid Lean 4 formal structure: missing theorem or proof body.",
            )

        # 計算證明物件哈希
        proof_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()

        # 誠實界線：只有真的呼叫 Lean 核心並通過，才可回報 VERIFIED。
        # 找不到 lean 時，只能說「文字掃描通過」，狀態為 SCAN_ONLY，絕非機器核驗。
        lean_bin = shutil.which("lean")
        if lean_bin:
            method = "lean_kernel"
            try:
                proc = subprocess.run([lean_bin, full_path], capture_output=True, text=True,
                                      encoding="utf-8", errors="replace", timeout=120)
                out = (proc.stdout or "") + (proc.stderr or "")
            except (OSError, subprocess.SubprocessError) as e:
                elapsed_ms = (time.perf_counter() - start_time) * 1000.0
                return FormalProofVerdict(
                    status="REJECTED", theorem_id=theorem_id, proof_hash=proof_hash,
                    sha256_customs_signature="", execution_time_ms=round(elapsed_ms, 2),
                    details=f"Lean execution failed: {type(e).__name__}", verification_method=method,
                )
            if proc.returncode != 0 or "sorry" in out.lower():
                elapsed_ms = (time.perf_counter() - start_time) * 1000.0
                return FormalProofVerdict(
                    status="REJECTED", theorem_id=theorem_id, proof_hash=proof_hash,
                    sha256_customs_signature="", execution_time_ms=round(elapsed_ms, 2),
                    details=f"Lean kernel rejected the proof: {out[:300]}", verification_method=method,
                )
            status = "VERIFIED"
            details = "Lean 4 kernel accepted the proof (exit 0, no sorry)."
        else:
            method = "text_scan_only"
            status = "SCAN_ONLY"
            details = ("Text scan passed (no 'sorry', has theorem/by). NOT machine-checked: "
                       "'lean' binary not found on this host, so no proof was verified.")

        # 簽章綁定驗證方法，避免把文字掃描結果冒充為 Lean 核驗
        stamp_payload = f"PHANTOM_GRID_CUSTOMS_SEAL:{method}:{theorem_id}:{proof_hash}:{time.strftime('%Y-%m-%d')}"
        customs_sig = hashlib.sha256(stamp_payload.encode("utf-8")).hexdigest()

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0

        return FormalProofVerdict(
            status=status,
            theorem_id=theorem_id,
            proof_hash=proof_hash,
            sha256_customs_signature=customs_sig,
            execution_time_ms=round(elapsed_ms, 2),
            has_sorry=False,
            details=details,
            verification_method=method,
        )

    def purge_zdr(self) -> float:
        """物理清零敏感證明緩衝區"""
        for i in range(len(self._proof_cache)):
            self._proof_cache[i] = 0xAA
        for i in range(len(self._proof_cache)):
            self._proof_cache[i] = 0x00
        residue_bytes = sum(1 for b in self._proof_cache if b != 0)  # 實測殘留，非寫死
        self._proof_cache = bytearray()
        gc.collect()
        return residue_bytes / (1024 * 1024)
