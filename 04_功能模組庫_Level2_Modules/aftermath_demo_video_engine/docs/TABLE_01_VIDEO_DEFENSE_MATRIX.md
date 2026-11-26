# Table 01: Video Production & Visual Safety Defense Matrix

| Phase | Node | Core Spec | Anti-Pattern | Hard Gate | Damping Recovery |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Phase 1: Ingress | AudioAnchor | 02:59 (9 Acts), -14 LUFS, 165 WPM | Rushed pacing, clipping peaks | Peak <= -1.0 dBTP, 0.5s pause | Auto-normalize gain & pad transitions |
| Phase 2: Staging | VectorAbstractor | Vector UI cards, 85/10/5 palette | Tiny 12pt raw screen capture | Nodes <= 5, contrast > 16:1 | Dim background to 35% & spotlight |
| Phase 3: Compute | MotionDriver | 0.45s-0.60s Cubic-Bezier motion | Static >4s or bouncy spin effects | Micro-motion every 3-5s | Clamp transition duration to 0.50s |
| Phase 4: Governance | SafeExporter | 80% Title Safe, 1920x1080 PNG | Subtitle overlap with player bar | H1 >= 40pt, Body >= 18pt | 1.35x font boost & 2-Pass ZDR purge |
