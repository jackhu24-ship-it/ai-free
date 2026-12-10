# PG-MOD-31-DYNAMIC-DIAGRAM · Dynamic Interactive Diagram & 4K Billboard Pro Studio Engine

> Domain: `ORCHESTRATOR` ｜ Tier: `SS-TIER` ｜ Drawer: `母庫根目錄`

## 模組定位
Dynamic Interactive Diagram & 4K Billboard Pro Studio Engine：提供本模組的專屬運算、門禁與共接能力。

## 硬門禁
- `resolution`: `3840x2160 (4K Billboard) / Responsive Vector`
- `fps`: `60`
- `title_safe_ratio`: `0.8`
- `negative_space_ratio`: `0.35`
- `max_cognitive_nodes`: `5`
- `palette_restraint`: `85% Neutral / 10% Structure / 5% Accent`
- `zdr_wipe_passes`: `2`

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
- 全域技能：`.agents/skills/dynamic-diagram-engine/SKILL.md`
