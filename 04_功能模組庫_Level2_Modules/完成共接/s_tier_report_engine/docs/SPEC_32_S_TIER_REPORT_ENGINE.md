# PG-MOD-32-S-REPORT-ENGINE SPECIFICATION
## S-Tier Dual-Track Report & Commercial Deck Autonomous Synthesis Engine
**Version**: 1.0.0-SOVEREIGN-ENTERPRISE  
**Authority**: Supreme Sovereign Jack Hu x Commander Xiaomi (Rule 104 / Rule 105 / Rule 172)  
**Security Standard**: ASIL-D Hardware E-STOP (50GB VRAM) & 2-Pass ZDR (0.00MB)

---

### 1. Mission Overview
PG-MOD-32-S-REPORT-ENGINE serves as the sovereign enterprise pipeline for generating Tier-1 / S-Tier reports, investor memorandums, and competition pitch decks. It enforces strict page-count locks, content-first visual restraint (85% neutral / 10% structure / 5% accent), cognitive compression (<= 5 nodes/slide), and zero-break 16:9 PDF print output.

---

### 2. Four Figures & One Table Specification (Pure ASCII / Mermaid)

#### 2.1 Figure 1: System Topology
See `diagrams/01_system_topology.mmd`.

#### 2.2 Figure 2: Lifecycle Sequence
See `diagrams/02_lifecycle_sequence.mmd`.

#### 2.3 Figure 3: Dynamic Page Lock & Damping State Machine
See `diagrams/03_state_transition.mmd`.

#### 2.4 Figure 4: Market Grounding & ZDR Safety Boundaries
See `diagrams/04_safety_boundaries.mmd`.

#### 2.5 Table 1: Full-Phase Resource Allocation & Defense Matrix
See `docs/TABLE_01_DEFENSE_MATRIX.md`.

---

### 3. Dual-Track Operational Governance
#### 3.0 Bone-Skin Decoupled Theme Engine (骨肉解耦・動態換膚架構)
* **「骨（結構與排版紀律）」嚴格鎖定**：
  - 永遠守住 1～10 頁（賽事戰術組）或 1～12 頁（商業提案組）。
  - 1 頁 1 張獨立 16:9 畫面，不多不少剛好整頁，@page 零破版。
  - 資訊為主、陪襯為輔（85% 中性主體 / 10% 品牌動線 / 5% 強調色聚光燈）。
  - 單頁 $\le 5$ 節點、字級地板 $\ge 18\text{pt}$，防破版阻尼保護。
* **「肉（視覺風格皮膚）」完全動態可變、不設上限**：
  - 每次生成可根據簡報主題氣質自動適配（生醫新藥 ➔ 冰川生醫科研；綠能 ➔ 永續翠綠；高奢 ➔ 愛馬仕暖橘；基金 ➔ 瑞士極簡白；硬核演算法 ➔ 賽博曜石藍）。
  - 支援自然語言即時創作專屬調色盤（如「愛馬仕暖橘皮革感」、「蘋果極簡銀白風」）。
  - 支援「把這版好看的樣式存成參考模板」永久入庫復用。

#### 3.1 Hierarchical Auto-Resolution (分層自動匹配預設對照)
| 統帥/用戶輸入口令 | 系統自動帶入預設頁數 | 系統自動帶入預設皮膚 |
| :--- | :--- | :--- |
| 「幫我做一份『XXXX』的報告 / 商業簡報」（未指定風格與頁數） | **12 頁**（商業提案組，1 頁 1 張） | **賽博曜石藍**（cyber_obsidian，全軍系統預設） |
| 「幫我做一份『XXXX』的黑客賽事簡報」（未指定風格與頁數） | **10 頁**（賽事戰術組，1 頁 1 張） | **賽博曜石藍**（cyber_obsidian，全軍系統預設） |
| 「幫我做一份『XXXX』的報告，用瑞士極簡白」（指定風格） | **12 頁**（商業提案組，1 頁 1 張） | **瑞士極簡白**（swiss_editorial，用戶明確指定） |

1. **Track 1: Hackathon Tactical Deck (Strict 1..10 Slides)**
   - Strict 10-slide boundary aligned with 240s pitch pacing.
   - P01 Cover -> P02 Pain Points -> P03 Solution -> P04 System Architecture -> P05 Live Demo / Benchmark -> P06 Moat I -> P07 Moat II -> P08 Business & ROI -> P09 Team & Roadmap -> P10 CTA.
2. **Track 2: Commercial & Proposal Deck (Strict 1..12 Slides)**
   - Strict 12-slide boundary aligned with institutional review.
   - Includes full 4-layer BOM breakdown, unit economics, regulatory pass-throughs, and multi-scenario returns.
3. **Decoupled Skin Themes**:
   - `swiss_editorial`: Clean warm paper white (#F8F7F4), ink black (#111111), international orange accent (#FF4F00).
   - `titanium_luxury`: Deep titanium black (#121215), gold accent (#D4AF37).
   - `cyber_obsidian`: Deep space navy (#0B1120), cyan accent (#00F0FF).
   - `bauhaus_studio`: Minimalist architectural structure with primary accents.
