# PG-MOD-PUF-TRUST: SRAM PUF Hardware Root of Trust & Anti-Tamper Zeroize Engine

## 1. Overview
PG-MOD-PUF-TRUST defends against physical probing, enclosure breach, and bus replay attacks.
It leverages microscopic silicon variations (SRAM PUF fingerprint) and conductive enclosure
chassis loops to detect physical intrusion, triggering instant microsecond hardware zeroize
under FIPS 140-3 Level 4 and ISO 21434 standards.

## 2. Technical Invariants
- SRAM PUF Authentication: 64-bit chip challenge-response signature.
- Active Enclosure Loop: Instant tamper trip if enclosure conductive trace is opened.
- Hardware Zeroize: Clears cryptographic keys and performs 2-Pass ZDR memory purge (0.00MB).
