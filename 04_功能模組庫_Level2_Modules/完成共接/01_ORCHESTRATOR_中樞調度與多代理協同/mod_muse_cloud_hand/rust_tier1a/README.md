# rust_tier1a — PG-MOD-107 Tier 1A Rust bridge

Status: **COMPILED_VERIFIED_GNULLVM** (sealed 2026-12-11, verified same day)

Verification record: first sandbox attempts (2026-12-11) were blocked by the host
linker (GNU: missing `libgcc_eh`; MSVC: `link.exe` absent). Fixed per commander
order by installing the `stable-x86_64-pc-windows-gnullvm` toolchain via rustup
(rustc 1.100.1), matching the machine's `~/.cargo/config` default target.
`cargo +stable-x86_64-pc-windows-gnullvm test` in the sandbox copy: **5 passed, 0 failed**.
`cargo run` demo also passed (dispatch JSON printed, item approved, scratch zeroized).

Per Rule 257, cargo builds/tests must never run on `G:\我的雲端硬碟\`.
When the commander orders the software-download phase:

```powershell
# 1. Copy this whole rust_tier1a/ directory to the NVMe sandbox, e.g.
#    C:\Users\user\mirror_sandbox\mod_muse_cloud_hand\rust_tier1a\
# 2. In that sandbox copy only:
cargo +stable-x86_64-pc-windows-gnullvm test -- --nocapture
cargo +stable-x86_64-pc-windows-gnullvm run
```

Unit tests cover: over-budget rejection + wipe, non-HTTPS rejection + wipe,
circuit-breaker block + wipe, valid approval + wipe, and dispatch validation
(stop token / privacy / ALWAYS_ASK). Expected: 5 passed.

Known limits (documented, not hidden): `LocalScratchBuffer::wipe_now` zeroizes
the live `Vec<u8>` elements; reallocation slack beyond `len` is not reachable
from safe Rust. The Python track mirrors the same buffer-zeroize semantics.
