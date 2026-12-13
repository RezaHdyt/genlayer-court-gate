# Mission 101 entry — paste-ready (DO NOT SUBMIT without user yes)

Mission: Internet Court: Partner Demo Lab (id 101, Builders/Projects,
20–4,000 PTS, ends 2027-01-01 23:59 UTC, 7 submissions at last check).
Requires Discord role builder-wg. Evidence types accepted include
YouTube Short, X Post, GitHub Repository, GenLayer Studio Contract,
GenLayer Explorer Contract.

## Title
CourtGate — verify before you pay (Certisyn × Internet Court × GenLayer)

## Description / short note
Partner used: Certisyn, the pre-transaction independent-verification layer
of the Internet Court stack. API calls: GET certisyn.com/api/v1/verification/
capability (coverage domains/registers), GET certisyn.com/api/v1/registry/
search (counterparty verdict), and GET certisyn.com/api/v1/public/scorecard/
<vro_code> (determination resolution) — all public, no key.

Where it enters the contract: CourtGate escrows an agent-to-agent payment
naming the exact reliance and determination code. In verify_gate(), GenLayer
validators fetch the Certisyn capability endpoint (and scorecard) inside
consensus and judge the gate under Certisyn's four outcomes. Only ADMIT /
ADMIT_WITH_CONDITIONS activates the escrow; UNDETERMINED is never upgraded.
Live on Studionet (0xAcD2e642b7c39Ad3452f9B5f45E83fC4889C7650): an orbital-
telemetry reliance with declared coverage but no determination code returned
UNDETERMINED, blocked, and refunded; an out-of-coverage code-quality claim
did the same. If delivery is disputed after the gate, the validator jury
adjudicates evidence and splits the escrow — Internet Court pattern.
Reproducible via SKILL.md + app/partner_check.mjs + deploy script.

## Evidence entries
1. Type: GitHub Repository — https://github.com/RezaHdyt/genlayer-court-gate
2. Type: YouTube Short — TO ADD after upload (video/court-gate-demo.mp4,
   45.0s, 1080x1920; upload needs user yes; suggested title below)
3. Type: GenLayer Explorer Contract —
   https://explorer-studio.genlayer.com/address/0xAcD2e642b7c39Ad3452f9B5f45E83fC4889C7650
   (if host rejected, use Studio import URL:
   https://studio.genlayer.com/?import-contract=0xAcD2e642b7c39Ad3452f9B5f45E83fC4889C7650)

## YouTube Short upload (pending user yes)
Title: CourtGate — verify before you pay | Internet Court × Certisyn × GenLayer
Description: Agent escrow gated by Certisyn independent verification,
adjudicated by GenLayer validators. Mission 101 Partner Demo Lab.
Repo: https://github.com/RezaHdyt/genlayer-court-gate
Contract (Studionet): 0xAcD2e642b7c39Ad3452f9B5f45E83fC4889C7650

## Proof summary
- Partner call live: capability 4 domains / 29 declared registers, orbital
  established; registry search Acme Corporation verdict "pass".
- Gate txs: verify_gate cg-1 0x78c5ad2d…f1b → UNDETERMINED → refund
  0x888af826…bfc1; cg-2 retry 0x165b92e6…2525 → UNDETERMINED → refund
  0xe2f7f4e5…9020. Full record in deploy/deployment.json.
- Tests: direct-mode 4/4 passed (legacy API run); v0.4 contract verified by
  live deploy + gate exercise. genvm-lint check hangs in this sandbox
  (90s timeout, exit 124) — documented, same as FairDeposit build.
