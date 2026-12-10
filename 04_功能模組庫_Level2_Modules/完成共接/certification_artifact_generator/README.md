# PG-MOD-CERTIFICATION-ARTIFACT-GENERATOR · Certification Artifact Generator

> Domain: `ORCHESTRATOR` ｜ Tier: `LEVEL-2-SOVEREIGN-OPERATOR` ｜ Drawer: `完成共接`

## 模組定位
Certification Artifact Generator：提供本模組的專屬運算、門禁與共接能力。

## 硬門禁
- `latency_us`: `1.85`
- `vram_gb`: `50.0`
- `damping`: `1.35`
- `zdr_passes`: `3`

## 目錄
| 抽屜 | 內容 |
| :-- | :-- |
| `docs/` | 規格白皮書與生命週期 |
| `diagrams/` | 4 張 Mermaid 架構圖 |
| `config/` | task_spec 與硬門禁 |
| `src/` | 雙軌算子與狀態機 |
| `tests/` | 白盒閉環與黑盒壓測 |
| `assets/` | 封面與審計收執 |

## 共接
- 全域設定：`config/comprehensive_module_matrix.yaml`、`config/intent_alias_router.yaml`、`GLOBAL_ELEMENTS_REGISTRY.md`
- 全域技能：`.agents/skills/certification-artifact-generator/SKILL.md`
