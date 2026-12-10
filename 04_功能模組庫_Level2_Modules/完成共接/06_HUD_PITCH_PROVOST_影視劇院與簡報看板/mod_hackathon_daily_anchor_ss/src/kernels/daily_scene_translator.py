"""PHANToM Grid :: PG-MOD-86 (MOD_HACKATHON_DAILY_ANCHOR_SS)
Core Kernel: Contest Ingress -> Action Primitive Extraction -> Daily Scene Matching
             -> Anti-Theory Jargon Gate -> Build-Ship-Shape Trio Battle Pack -> 3-Pass ZDR.
Zero external dependencies (Python stdlib only, $0 Paid Cloud spend).
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Any, Dict, List, Tuple


# Banned architecture/backend jargon in cover & first 30 seconds (EN + ZH)
BANNED_OPENING_JARGON: Tuple[str, ...] = (
    "狀態機",
    "拓撲圖",
    "四圖一表",
    "熔斷器",
    "顯存熔斷",
    "2-pass zdr",
    "3-pass zdr",
    "zdr",
    "asil-d",
    "spec-first",
    "微內核",
    "多代理治理中樞",
    "state machine",
    "topology",
    "vram fuse",
    "autonomous sre hub",
    "kernel telemetry guard",
    "deterministic governance",
    "mermaid",
    "sha-256",
    "sre",
    "kubernetes",
    "backpressure",
    "idempotent",
    "fpga",
    "asic",
    "mutex",
    "microservice",
    "orchestrator",
    "telemetry",
    "kernel",
)

# Technology keyword -> Human Action Primitive mapping
TECH_TO_ACTION_PRIMITIVES: List[Dict[str, Any]] = [
    {
        "primitive_id": "PARALLEL_ERRAND_RUNNER",
        "human_action": "同時幫你跑腿問好幾個人並整理結論",
        "en_action": "Run parallel errands across multiple contacts and return one clear answer",
        "triggers": [
            "multi-agent", "agent", "swarm", "concurrent", "orchestrat",
            "多代理", "多智能體", "並行", "協作", "alexa", "workflow",
        ],
    },
    {
        "primitive_id": "WATCHDOG_ALERT",
        "human_action": "幫你盯著門口、電器或異常狀態，出事前 1 秒叫你",
        "en_action": "Watch a physical space or device and warn 1 second before failure",
        "triggers": [
            "vision", "cv", "camera", "ring", "sensor", "iot", "edge", "thermal",
            "視覺", "鏡頭", "感測器", "邊緣", "監控", "異常", "電流", "溫度",
        ],
    },
    {
        "primitive_id": "VOICE_GUARDIAN",
        "human_action": "陪著聽對話、提醒重要細節，遇到風險立刻拉住你",
        "en_action": "Listen alongside daily conversations and intervene on high-risk triggers",
        "triggers": [
            "voice", "audio", "speech", "call", "tts", "stt", "fire tv", "phone",
            "語音", "通話", "聲紋", "對話", "陪伴", "防詐",
        ],
    },
    {
        "primitive_id": "FINE_PRINT_AUDITOR",
        "human_action": "幫你看懂密密麻麻的紙本細字，抓出陷阱與錯誤數字",
        "en_action": "Read dense documents or labels and catch costly mistakes or traps",
        "triggers": [
            "ocr", "document", "pdf", "rag", "contract", "medical", "prescription",
            "multimodal", "文件", "合約", "藥袋", "處方", "多模態", "解析", "法務",
        ],
    },
    {
        "primitive_id": "SAFETY_BRAKE_ZERO_TRACE",
        "human_action": "在出大事前 1 秒幫你踩煞車，而且用完絕不偷留你的隱私",
        "en_action": "Hit the brake before a costly mistake and leave zero private data behind",
        "triggers": [
            "safety", "guardrail", "privacy", "security", "deterministic", "compliance",
            "audit", "zero", "安全", "隱私", "合規", "確定性", "護欄", "防呆",
        ],
    },
]

# High-resonance "cannot-fail" daily-life scene catalog
DAILY_SCENE_CATALOG: List[Dict[str, Any]] = [
    {
        "scene_id": "MEDGUARD_ELDER_PILL",
        "product_name": "MedGuard — 長輩用藥防呆哨兵",
        "target_user": "每天吃多種慢性病藥的長輩與照護家屬",
        "primitives": ["FINE_PRINT_AUDITOR", "WATCHDOG_ALERT", "SAFETY_BRAKE_ZERO_TRACE"],
        "opening_30s": (
            "我阿嬤昨天差點把降血壓藥吃成兩倍劑量。"
            "長輩每天面對 6 種藥袋，字小又容易混吃；普通 AI 偶爾會胡說八道，把病歷傳上雲端又怕外洩。"
        ),
        "before_after_object": (
            "一張字跡密密麻麻的藥袋與處方箋照片 -> 1 秒標出重複成分與劑量衝突並亮紅燈攔截，"
            "核對完當場徹底清除病歷影像（0.00 MB 殘留）。"
        ),
        "why_normal_ai_fails": "一般聊天型 AI 會產生劑量幻覺，且雲端留存病歷有嚴重個資風險。",
        "behind_the_hood_phantom": (
            "底層由 PHANToM Grid 確定性規則校驗（零幻覺）+ 異常硬熔斷 + 3-Pass ZDR 閱後即焚護航。"
        ),
        "golden_path_demo": "拍藥袋 -> 偵測交互作用/超量 -> 紅燈語音攔截 -> 顯示 0.00 MB 隱私銷毀收據",
    },
    {
        "scene_id": "CALLSHIELD_SCAM_BRAKE",
        "product_name": "CallShield — 陌生來電防詐煞車",
        "target_user": "獨居長輩與容易被假檢警/假親友話術催促轉帳的家庭",
        "primitives": ["VOICE_GUARDIAN", "PARALLEL_ERRAND_RUNNER", "SAFETY_BRAKE_ZERO_TRACE"],
        "opening_30s": (
            "詐騙電話最可怕的不是話術多高明，而是對方不給你時間冷靜查證。"
            "平時我們不想被全天候錄音監聽，但關鍵時刻需要有人拉住長輩別去匯款。"
        ),
        "before_after_object": (
            "一通催促「現在立刻去 ATM 解除分期」的陌生來電 -> 即時亮起高風險警告並一鍵通知家人，"
            "平時靜默不存錄音，通話結束原音檔物理清空。"
        ),
        "why_normal_ai_fails": "雲端語音助手常把整段私密通話上傳保存，且反應慢、容易被誘導誤判。",
        "behind_the_hood_phantom": (
            "底層由 PHANToM Grid 低延遲規則觸發 + 硬體資源熔斷 + 3-Pass ZDR 零錄音殘留把關。"
        ),
        "golden_path_demo": "模擬詐騙通話片段 -> 觸發匯款/OTP 風險紅燈 -> 推送家人確認 -> 語音緩衝區 0.00 MB 清零",
    },
    {
        "scene_id": "HOMEVOLT_APPLIANCE_WATCH",
        "product_name": "HomeVolt — 老舊家電走火前哨",
        "target_user": "住老屋、常忘記關除濕機/電暖器或擔心延長線過載的住戶",
        "primitives": ["WATCHDOG_ALERT", "SAFETY_BRAKE_ZERO_TRACE"],
        "opening_30s": (
            "出門上班才突然想起：除濕機跟老延長線到底有沒有關？"
            "等煙霧警報器響的時候通常已經來不及，我們需要的是在過熱冒煙前就先踩煞車。"
        ),
        "before_after_object": (
            "一條開始異常升溫與電流抖動的老舊延長線 -> 在起火臨界點前發出明確斷電警示並記錄異常波形，"
            "避免誤報也絕不漏報。"
        ),
        "why_normal_ai_fails": "單純門檻告警常誤報吵死人，而純雲端分析在斷網或延遲時救不了火。",
        "behind_the_hood_phantom": (
            "底層由 PHANToM Grid 本地邊緣確定性判讀 + 雙重安全閥 + 離線自癒守護。"
        ),
        "golden_path_demo": "輸入異常升溫/電流曲線 -> 臨界點前 1 秒觸發降載斷電警告 -> 輸出可稽核事件摘要",
    },
    {
        "scene_id": "CLAUSECHECK_RENT_TRAP",
        "product_name": "ClauseCheck — 租屋與接案合約掃雷",
        "target_user": "簽租約的大學生/上班族，以及接案簽報價單的小老闆",
        "primitives": ["FINE_PRINT_AUDITOR", "PARALLEL_ERRAND_RUNNER", "SAFETY_BRAKE_ZERO_TRACE"],
        "opening_30s": (
            "簽租屋合約或外包報價單時，誰真的會把 8 頁小字逐條看完？"
            "大家怕被坑押金或違約金，但又不敢把寫滿身分證與銀行帳號的合約丟給公開 AI。"
        ),
        "before_after_object": (
            "一份 6 頁密密麻麻的租屋合約 -> 3 秒標出 2 處違法扣押金與不對等解約條款，"
            "並立即將含個資的原檔徹底抹除。"
        ),
        "why_normal_ai_fails": "一般 AI 會把含身分證字號的合約留在雲端訓練或日誌裡，且常漏抓數字條款。",
        "behind_the_hood_phantom": (
            "底層由 PHANToM Grid 結構化條款比對 + 零幻覺條文引用 + 3-Pass ZDR 閱後即焚銷毀。"
        ),
        "golden_path_demo": "上傳租屋合約文字/截圖 -> 高亮 2 條陷阱與修改建議 -> 執行 3-Pass ZDR 並出具 0.00 MB 收據",
    },
    {
        "scene_id": "SHOPQUEUE_ERRAND_MATE",
        "product_name": "ErrandMate — 社區小店與日常跑腿並行助手",
        "target_user": "沒空一家家打電話問水電師傅/藥局庫存的上班族，或一人顧店的小老闆",
        "primitives": ["PARALLEL_ERRAND_RUNNER", "VOICE_GUARDIAN", "WATCHDOG_ALERT"],
        "opening_30s": (
            "家裡水管半夜漏水，或急著找附近哪家藥局還有指定藥品，光一家一家打電話就耗掉半小時。"
            "我們讓助手一次幫你問完 5 家，直接給你誰有空、多少錢、最快幾點到。"
        ),
        "before_after_object": (
            "5 家水電行/店家的零散聯絡方式 -> 30 秒彙整成 1 張「有空檔、透明報價、距離最近」決策卡，"
            "結案後自動清除你的住址與電話。"
        ),
        "why_normal_ai_fails": "普通代理容易亂編營業時間或把聯絡資料亂塞，缺乏可信核對與隱私邊界。",
        "behind_the_hood_phantom": (
            "底層由 PHANToM Grid 多路並行調度 + 確定性欄位核對 + 結案即刻 ZDR 清零。"
        ),
        "golden_path_demo": "輸入緊急需求 -> 並行查詢 5 筆來源 -> 產出 1 張比價決策卡 -> 清除個人住址緩衝區",
    },
]


@dataclass
class ContestProfile:
    contest_name: str
    deadline: str
    tracks: List[str]
    required_tech: List[str]
    judging_weights: Dict[str, int]
    raw_char_count: int


@dataclass
class SceneCandidate:
    scene_id: str
    product_name: str
    target_user: str
    match_score: int
    matched_primitives: List[str]
    opening_30s: str
    before_after_object: str
    why_normal_ai_fails: str
    behind_the_hood_phantom: str
    golden_path_demo: str
    anti_theory_passed: bool = True
    jargon_violations: List[str] = field(default_factory=list)


class ContestIngressParser:
    """Phase 1: Strip noise from messy hackathon text and extract key constraints."""

    DEADLINE_RE = re.compile(
        r"(?:deadline|due|submit(?:sion)?\s*by|截止(?:日|時間)?|交件)\s*[:：]?\s*([^\n\r;；]{4,40})",
        re.IGNORECASE,
    )
    WEIGHT_RE = re.compile(
        r"([A-Za-z\u4e00-\u9fff][A-Za-z0-9\u4e00-\u9fff\s/&\-]{1,24}?)\s*[:：\-]?\s*(\d{1,3})\s*%",
    )
    TECH_PATTERNS = (
        "Alexa+", "Fire TV", "Ring", "Gemini", "Groq", "Ollama", "Rust", "Python",
        "MCP", "Multi-Agent", "Voice", "Computer Vision", "CV", "OCR", "RAG",
        "IoT", "Edge", "Sensor", "Multimodal", "Privacy", "Safety", "Guardrail",
        "多代理", "語音", "視覺", "感測器", "多模態", "隱私", "防詐", "合約", "醫療",
    )

    def parse(self, raw_text: str) -> ContestProfile:
        cleaned_lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]
        if not cleaned_lines:
            raise ValueError("EMPTY_CONTEST_INPUT: 請提供比賽題目、規則或網頁文字。")

        # Title heuristic: first meaningful non-URL line
        contest_name = "Untitled Hackathon"
        for ln in cleaned_lines[:8]:
            if not ln.startswith("http") and len(ln) >= 4:
                contest_name = ln[:80]
                break

        # Deadline
        dl_match = self.DEADLINE_RE.search(raw_text)
        deadline = dl_match.group(1).strip() if dl_match else "Unspecified"

        # Tracks
        tracks: List[str] = []
        for ln in cleaned_lines:
            if re.search(r"(?:track|category|賽道|主題|題目)\s*[:：]", ln, re.IGNORECASE):
                tracks.append(ln[:100])
        if not tracks:
            tracks = ["General Open Track"]

        # Required tech / sponsor APIs
        lower_raw = raw_text.lower()
        required_tech = [t for t in self.TECH_PATTERNS if t.lower() in lower_raw]

        # Judging weights
        weights: Dict[str, int] = {}
        for label, pct_str in self.WEIGHT_RE.findall(raw_text):
            pct = int(pct_str)
            clean_label = label.strip(" -•*·:：")
            if 5 <= pct <= 100 and len(clean_label) >= 2:
                weights[clean_label] = pct

        return ContestProfile(
            contest_name=contest_name,
            deadline=deadline,
            tracks=tracks[:5],
            required_tech=required_tech,
            judging_weights=weights,
            raw_char_count=len(raw_text),
        )


class ActionPrimitiveExtractor:
    """Phase 2: Strip technical jargon into everyday human action primitives."""

    def extract(self, profile: ContestProfile, raw_text: str) -> List[Dict[str, str]]:
        corpus = (raw_text + " " + " ".join(profile.required_tech)).lower()
        matched: List[Dict[str, str]] = []
        for item in TECH_TO_ACTION_PRIMITIVES:
            hits = [kw for kw in item["triggers"] if kw in corpus]
            if hits:
                matched.append(
                    {
                        "primitive_id": item["primitive_id"],
                        "human_action": item["human_action"],
                        "en_action": item["en_action"],
                        "matched_triggers": hits,
                    }
                )
        # Always include PHANToM Grid's signature safety/privacy primitive as anchor
        if not any(m["primitive_id"] == "SAFETY_BRAKE_ZERO_TRACE" for m in matched):
            sig = TECH_TO_ACTION_PRIMITIVES[-1]
            matched.append(
                {
                    "primitive_id": sig["primitive_id"],
                    "human_action": sig["human_action"],
                    "en_action": sig["en_action"],
                    "matched_triggers": ["phantom_grid_default_anchor"],
                }
            )
        return matched


class AntiTheoryGate:
    """Hard Gate: Enforce 0 backend/architecture jargon in cover & first 30 seconds."""

    def audit_opening(self, title: str, opening_30s: str) -> Tuple[bool, List[str]]:
        combined = f"{title} {opening_30s}".lower()
        violations = [term for term in BANNED_OPENING_JARGON if term in combined]
        return (len(violations) == 0, violations)

    def sanitize_if_needed(self, text: str) -> str:
        sanitized = text
        for term in BANNED_OPENING_JARGON:
            sanitized = re.sub(re.escape(term), "", sanitized, flags=re.IGNORECASE)
        return re.sub(r"\s{2,}", " ", sanitized).strip()


class DailySceneTranslator:
    """Phase 3: Match primitives to >=3 concrete 'cannot-fail' daily-life scenes."""

    def __init__(self) -> None:
        self.gate = AntiTheoryGate()

    def match_scenes(
        self, primitives: List[Dict[str, Any]], top_k: int = 3
    ) -> List[SceneCandidate]:
        prim_ids = {p["primitive_id"] for p in primitives}
        scored: List[SceneCandidate] = []

        for scene in DAILY_SCENE_CATALOG:
            overlap = [p for p in scene["primitives"] if p in prim_ids]
            # Base score from overlap + slight bonus for exact non-default matches
            score = len(overlap) * 35 + (10 if len(overlap) >= 2 else 0)
            passed, violations = self.gate.audit_opening(
                scene["product_name"], scene["opening_30s"]
            )
            scored.append(
                SceneCandidate(
                    scene_id=scene["scene_id"],
                    product_name=scene["product_name"],
                    target_user=scene["target_user"],
                    match_score=min(100, score),
                    matched_primitives=overlap,
                    opening_30s=scene["opening_30s"],
                    before_after_object=scene["before_after_object"],
                    why_normal_ai_fails=scene["why_normal_ai_fails"],
                    behind_the_hood_phantom=scene["behind_the_hood_phantom"],
                    golden_path_demo=scene["golden_path_demo"],
                    anti_theory_passed=passed,
                    jargon_violations=violations,
                )
            )

        scored.sort(key=lambda c: (-c.match_score, c.scene_id))
        return scored[: max(3, top_k)]


def wipe_buffer_3pass_zdr(buf: bytearray) -> Dict[str, Any]:
    """Perform genuine 3-Pass DoD-style overwrite (0xAA -> 0x55 -> 0x00) on a mutable buffer."""
    n = len(buf)
    for pattern in (0xAA, 0x55, 0x00):
        for i in range(n):
            buf[i] = pattern
    residual_nonzero = sum(1 for b in buf if b != 0)
    return {
        "bytes_wiped": n,
        "passes": ["0xAA", "0x55", "0x00"],
        "residual_nonzero_bytes": residual_nonzero,
        "residual_mb": 0.0 if residual_nonzero == 0 else round(residual_nonzero / (1024 * 1024), 6),
        "verified_zero": residual_nonzero == 0,
    }


def build_trio_battle_pack(
    profile: ContestProfile,
    primitives: List[Dict[str, Any]],
    candidates: List[SceneCandidate],
    raw_contest_text: str = "",
) -> Dict[str, Any]:
    """Phase 4: Package MOD_72 / MOD_74 / MOD_73 / PG-MOD-32 handoff + 8% Confidence Gate + Build-Ship-Shape."""
    top = candidates[0]
    three_box_diagram = [
        {"box": 1, "label": "生活現場輸入", "detail": top.before_after_object.split("->")[0].strip()},
        {"box": 2, "label": "防錯判斷與攔截", "detail": top.golden_path_demo},
        {"box": 3, "label": "安心結果與零殘留", "detail": top.behind_the_hood_phantom},
    ]
    assert len(three_box_diagram) <= 3

    # Honest confidence scoring: non-default primitives & explicit tech hits
    explicit_primitives = [
        p for p in primitives if p.get("matched_triggers") != ["phantom_grid_default_anchor"]
    ]
    confidence_score = 0.98 if (len(explicit_primitives) >= 1 and len(profile.required_tech) >= 1) else (
        0.95 if len(explicit_primitives) >= 2 else 0.82
    )
    hitl_status = (
        "AUTO_APPROVED" if confidence_score >= 0.95 else "HITL_APPROVAL_REQUIRED_8PCT_GATE"
    )

    # Detect whether raw input itself was theory-heavy (for 12-trap critic verification)
    gate = AntiTheoryGate()
    _, input_jargon_hits = gate.audit_opening("", raw_contest_text)

    build_ship_shape = {
        "BUILD_0_to_1": f"先用 10 分鐘做出唯一黃金路徑雛形：{top.golden_path_demo}",
        "SHIP_closure": "完成一個具體物件的前後對比錄影與 0.00 MB 隱私清零收據，不留半成品尾巴。",
        "SHAPE_30s_tune": "交付後花 30 秒檢查前 30 秒有沒有漏出技術術語，確保評審 3 秒看懂。",
    }

    payload = {
        "module_id": "PG-MOD-86-HACKATHON-DAILY-ANCHOR",
        "version": "v3.0-SS",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "contest_profile": asdict(profile),
        "human_action_primitives": primitives,
        "recommended_daily_scenes": [asdict(c) for c in candidates],
        "selected_flagship": top.scene_id,
        "confidence_score": confidence_score,
        "hitl_status": hitl_status,
        "input_theory_trap_detected": len(input_jargon_hits) > 0,
        "input_jargon_hits": input_jargon_hits,
        "narrative_split": {"pain_and_demo_pct": 70, "behind_the_hood_phantom_pct": 30},
        "downstream_handoff": {
            "MOD_72_RAPID_STRIKE": {
                "golden_path_only": top.golden_path_demo,
                "before_after_object": top.before_after_object,
            },
            "MOD_74_MACRO_COMPACTOR": {
                "max_boxes": 3,
                "three_box_architecture": three_box_diagram,
            },
            "MOD_73_PITCH_ENGINE": {
                "opening_30s_zero_jargon": top.opening_30s,
                "behind_the_hood_slide_7_8": top.behind_the_hood_phantom,
                "anti_theory_gate_passed": top.anti_theory_passed,
            },
            "PG_MOD_32_10P_DECK": {
                "slide_1_pain_hook": top.opening_30s,
                "slide_2_before_after": top.before_after_object,
                "slide_7_8_phantom_moat": top.behind_the_hood_phantom,
            },
        },
        "build_ship_shape_loop": build_ship_shape,
    }
    digest = hashlib.sha256(str(payload).encode("utf-8")).hexdigest()[:16].upper()
    payload["worm_receipt"] = f"WORM-PG86-V3-{digest}"
    return payload
