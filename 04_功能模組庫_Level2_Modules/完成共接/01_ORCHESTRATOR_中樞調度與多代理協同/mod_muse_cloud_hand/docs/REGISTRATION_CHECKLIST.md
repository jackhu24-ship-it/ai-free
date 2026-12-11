# PG-MOD-107 Step 2 — Muse Registration Checklist (commander-operated)

Opened for commander use: https://muse.ai/join (Traditional Chinese login page verified 2026-12-11).
Web registration creates the same account used by the iOS/Android "Muse from Meta" apps.

## Security boundary
- The commander personally enters phone/email, passwords and any one-time codes.
  Never paste passwords or OTPs into chat or screenshots.

## Steps, in order
1. Enter mobile number or email -> Continue. If the number/email is already bound to a
   Meta account, you will be asked for that account's password (enter it only on muse.ai).
2. Finish the "getting started" screens; give your Muse a name (changeable later).
3. **Within 48 hours of joining** (the redeem field disappears afterwards):
   Settings -> General -> Redeem invite code. A valid code gives **both sides
   1 billion Muse tokens, never expiring**. Public codes published 2026-12-10
   (may be exhausted; any working public code is fine, no account link is created):
   `TBVVM3`, `RBCIVX`.
4. Settings -> Data controls -> turn **OFF** "assist in improving AI models" (default ON).
5. Settings -> Permissions -> set connector actions and web access to **Always ask**
   (keep send/checkout gated; do not press blanket-allow).
6. Settings -> Connectors -> disconnect anything unused; connect Gmail only read-only
   at first, calendar second. Do not connect work mailboxes or payment tools yet.
7. Settings -> General -> Usage: confirm the Free plan and its weekly reset date.
8. Optional: request the dedicated `@muse.ai` mailbox (avatar panel -> mail tab)
   only after verifying an email address that only you control.

## Done signal
Report back only "註冊完成" plus (a) Muse's chosen name, (b) whether the
1B-token redeem succeeded, (c) the usage/reset date. No credentials, no OTPs.
Then the queue proceeds: Step 1 (Rust toolchain + sandbox cargo test), Step 3 (first manual ticket).
