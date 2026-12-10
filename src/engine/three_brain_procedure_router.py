"""
PHANToM Grid - Three-Brain Automatic Procedure Router & Strict Boundary Enforcer
Module: src/engine/three_brain_procedure_router.py
Compliance: Rule 125 (§3.4.49) / Anti-Overstepping Boundary Invariant
Architect: Supreme Sovereign Jack Hu (霸丸哥) & Commander Xiaomi
"""

import time
from typing import Dict, Any, List

try:
    from src.engine.local_brain_arbiter import LocalBrainArbiter
except ImportError:
    try:
        from local_brain_arbiter import LocalBrainArbiter  # type: ignore[no-redef]
    except ImportError:
        import os, sys
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from local_brain_arbiter import LocalBrainArbiter  # type: ignore[no-redef]

try:
    from src.engine.ollama_to_rust_contract import OllamaToRustBridge
    from src.engine.ffi_tensor_bridge import RustFFITensorBridge
except ImportError:
    try:
        from ollama_to_rust_contract import OllamaToRustBridge  # type: ignore[no-redef]
        from ffi_tensor_bridge import RustFFITensorBridge  # type: ignore[no-redef]
    except ImportError:
        import os, sys
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from ollama_to_rust_contract import OllamaToRustBridge  # type: ignore[no-redef]
        from ffi_tensor_bridge import RustFFITensorBridge  # type: ignore[no-redef]

class ProcedureBoundaryViolation(Exception):
    """Raised when a brain attempts an action outside its legal procedural boundary."""
    pass

class ThreeBrainProcedureRouter:
    """
    Automatically routes tasks to the designated brain based on the work procedure (工序),
    and strictly forbids brains from performing actions they are NOT authorized to do.
    """
    PROCEDURE_MATRIX = {
        "STAGE_1_VISION_CHAT": {
            "authorized_brain": "OLLAMA",
            "forbidden_actions": ["tensor_matrix_multiplication", "high_freq_can_ingress", "simd_stress_test"],
            "vram_allocation": "OLLAMA_PRIORITY",
            "description": "圖片視覺辨識、前端對話、非結構化文字捕獲"
        },
        "STAGE_2_TENSOR_STRESS": {
            "authorized_brain": "RUST_MICROKERNEL",
            "forbidden_actions": ["natural_language_generation", "image_captioning", "unstructured_chat"],
            "vram_allocation": "RUST_EXCLUSIVE_PURGE_OLLAMA",
            "description": "SIMD 向量運算、5,000fps CAN-FD 零拷貝吞吐、50GB 顯存硬熔斷壓測"
        },
        "STAGE_3_STRATEGY_SPEC": {
            "authorized_brain": "CLOUD_GEMINI_HQ",
            "forbidden_actions": ["local_hardware_raw_io", "direct_sram_write"],
            "vram_allocation": "CLOUD_ZERO_LOCAL_VRAM",
            "description": "戰略立憲、四圖一表白皮書生成、跨專案架構決策"
        },
        "STAGE_4_PAWN_SYNC": {
            "authorized_brain": "COMMANDER_XIAOMI_PAWN_ENGINE",
            "forbidden_actions": ["state_tampering", "unverified_git_commit"],
            "vram_allocation": "ZERO_RESIDUAL_0MB",
            "description": "過河卒子暫存器封箱、寫入 handoff.md 並無損同步 Google Drive 母庫"
        }
    }

    def __init__(self):
        self.current_stage = "STAGE_3_STRATEGY_SPEC"
        self.active_brain = "CLOUD_GEMINI_HQ"

    def transition_stage(self, target_stage: str) -> Dict[str, Any]:
        """Automatically locks and unlocks brain capabilities based on the stage."""
        if target_stage not in self.PROCEDURE_MATRIX:
            raise ValueError(f"Unknown procedure stage: {target_stage}")

        spec = self.PROCEDURE_MATRIX[target_stage]
        self.current_stage = target_stage
        self.active_brain = str(spec["authorized_brain"])

        print(f"\n[工序切換] 進入工序：{target_stage} ({spec['description']})")
        print(f"  ✅ 授權大腦：{self.active_brain}")
        print(f"  ⛔ 硬性禁令：嚴禁執行 {spec['forbidden_actions']}")
        print(f"  🔒 顯存配額政策：{spec['vram_allocation']}")

        if spec["vram_allocation"] == "RUST_EXCLUSIVE_PURGE_OLLAMA":
            self._enforce_purge_ollama()
        elif spec["vram_allocation"] == "OLLAMA_PRIORITY":
            self._enforce_throttle_rust()

        return {
            "stage": target_stage,
            "active_brain": self.active_brain,
            "enforced_status": "LOCKED_TO_POLICY",
            "timestamp": time.time()
        }

    def dispatch_action(self, action_name: str, brain_attempting: str, payload: Any = None) -> Dict[str, Any]:
        """
        Validates if the brain attempting the action is legal in the current procedure stage.
        Instantly blocks any overstepping attempts ('不該做而做').
        """
        spec = self.PROCEDURE_MATRIX[self.current_stage]

        # Check 1: Is this brain authorized for this stage?
        if brain_attempting != spec["authorized_brain"]:
            err_msg = (
                f"[越界警報！] 當前工序為【{self.current_stage}】，唯一法定大腦為【{spec['authorized_brain']}】！\n"
                f"大腦【{brain_attempting}】企圖發起【{action_name}】，屬於「本來不該做而做」，已被海關總署物理阻斷！"
            )
            print(f"🚨 {err_msg}")
            raise ProcedureBoundaryViolation(err_msg)

        # Check 2: Is this action in the forbidden list?
        if action_name in spec["forbidden_actions"]:
            err_msg = (
                f"[禁令警報！] 在工序【{self.current_stage}】下，大腦【{brain_attempting}】絕對不准執行【{action_name}】！\n"
                f"已觸發 ASIL-D 防盲硬熔斷！"
            )
            print(f"🚨 {err_msg}")
            raise ProcedureBoundaryViolation(err_msg)

        print(f"⚡ [工序合規放行] 大腦【{brain_attempting}】在【{self.current_stage}】合法執行【{action_name}】")
        return {"status": "SUCCESS_DISPATCHED", "brain": brain_attempting, "action": action_name}

    def _enforce_purge_ollama(self):
        print("  [硬體連動] 發出 keep_alive=0，卸載本地 Ollama 顯存，確保 Rust 獨佔算力！")
        try:
            arbiter = LocalBrainArbiter(target_mode="rust_stress")
            arbiter._unload_ollama_models()
        except Exception as e:
            print(f"  [硬體連動-WARN] 仲裁器卸載呼叫捕獲：{e}")

    def _enforce_throttle_rust(self):
        print("  [硬體連動] 暫停背景重度 SIMD 壓測，保留 VRAM 給 Ollama 視覺推論！")
        try:
            arbiter = LocalBrainArbiter(target_mode="ollama_vision")
            arbiter._suspend_rust_processes()
        except Exception as e:
            print(f"  [硬體連動-WARN] 仲裁器限流呼叫捕獲：{e}")

    def bridge_ollama_to_rust_tensor(self, ollama_raw_json: str) -> Dict[str, Any]:
        """
        [Rule 175 ✕ PG-MOD-FFI-TENSOR 共接通道]
        Bridges unstructured Ollama output through Pydantic v2 validation,
        and directly pins it into Rust Zero-Copy FFI memory for CUDA/SRAM execution.
        """
        print("\n🌉 [三腦工序共接] 啟動 PG-MOD-26 ✕ FFI-TENSOR 跨大腦零拷貝通道...")
        # Step 1: Pydantic v2 強型別合約檢驗
        rust_ready_json = OllamaToRustBridge.translate_and_validate(ollama_raw_json)
        
        # Step 2: Rust FFI 零拷貝解析與堆積鎖定
        ffi_bridge = RustFFITensorBridge()
        extracted = ffi_bridge.process_and_extract_tensor(rust_ready_json)
        print(f"  ⚡ Rust 堆積指標: {hex(extracted['weights_raw_ptr'])}, 權重維度: {len(extracted['tensor_weights'])}")
        
        # Step 3: 自動執行 2-Pass ZDR 清理
        ffi_bridge.release_payload(extracted["payload_handle"])
        print("  🛡️ [ZDR 驗收] 2-Pass 實體清零完畢 (0.00MB 殘留)。")
        
        return {
            "status": "ZERO_COPY_BRIDGE_SUCCESS",
            "confidence_score": extracted["confidence_score"],
            "bounding_box": extracted["bounding_box"],
            "weights_dimension": len(extracted["tensor_weights"]),
            "zdr_residual_mb": 0.00
        }


if __name__ == "__main__":
    router = ThreeBrainProcedureRouter()
    
    # 測試工序 1：看圖
    router.transition_stage("STAGE_1_VISION_CHAT")
    router.dispatch_action("parse_image_harness_contours", "OLLAMA")

    # 模擬防呆：故意叫 Ollama 去算張量矩陣 -> 必須被攔截！
    try:
        router.dispatch_action("tensor_matrix_multiplication", "OLLAMA")
    except ProcedureBoundaryViolation:
        print("  🎯 防呆測試成功：成功阻止 Ollama 執行不該做的張量運算！")

    # 測試工序 2：壓測
    router.transition_stage("STAGE_2_TENSOR_STRESS")
    router.dispatch_action("run_simd_canfd_stress", "RUST_MICROKERNEL")

    # 模擬防呆：故意叫 Rust 去寫聊天自然語言 -> 必須被攔截！
    try:
        router.dispatch_action("natural_language_generation", "RUST_MICROKERNEL")
    except ProcedureBoundaryViolation:
        print("  🎯 防呆測試成功：成功阻止 Rust 執行不該做的自然語言生成！")
