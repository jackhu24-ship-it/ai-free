# M320_CHLOE_CONTEXT_DUB
Global context graph and register-aware subtitle engine. See docs/SPEC_M320_CONTEXT_DUB.md.

Run tests:
    python tests/test_closure.py
    python tests/run_test_task.py

Use:
    from m320_runner import M320ChloeContextRunner
    M320ChloeContextRunner(official_ascii_only=True, translator=my_llm).run(payload, audit_dir, ranks, glossary)

Work dir: R:\phantom_temp\M320_CHLOE_CONTEXT_DUB (falls back to temp when R:\ is absent); wiped by 2-Pass ZDR after every run.
HUD button wiring (127.0.0.1:9091/hud) is not implemented yet.
