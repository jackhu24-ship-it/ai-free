# Asset Drawer

| Asset | Requirement |
| :--- | :--- |
| `cover_image.png` | Rule 65 official 1920x1080 16:9 cover with HUD telemetry panel |
| `audit_receipts/` | WORM receipt JSON vault plus crossing_log.jsonl |
| `audit_receipts/.gitkeep` | Keeps the empty vault in version control |

The cover is generated at build time and must stay a real 1920x1080 PNG; the
closure gate reads the IHDR header and rejects any other dimension.
