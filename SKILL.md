---
name: court-gate
description: Verify-before-you-pay escrow for agent deals. Check a counterparty claim against Certisyn's public verification API, gate a GenLayer escrow on the four-outcome decision (ADMIT / ADMIT_WITH_CONDITIONS / REFUSE / UNDETERMINED), and adjudicate delivery disputes with a GenLayer validator jury (Internet Court pattern).
---

# CourtGate

Use when an agent is about to pay another agent and the deal stands on a
claim about the counterparty ("the node was in the claimed orbit", "the
telemetry is genuine") that should be checked before funds move.

## Flow

1. **Name the reliance** in one sentence. If you cannot, stop: UNDETERMINED.
2. **Partner pre-check** (Certisyn, keyless):
   `node app/partner_check.mjs "<counterparty>" <domain>`
   Reads `GET https://certisyn.com/api/v1/verification/capability` and
   `GET https://certisyn.com/api/v1/registry/search?q=<counterparty>`.
3. **Escrow**: buyer calls `create_deal(seller, service, reliance, domain,
   vro_code)` with the payment as value on CourtGate (Studionet
   `0xAcD2e642b7c39Ad3452f9B5f45E83fC4889C7650`, or deploy your own from
   `contracts/court_gate.py`).
4. **Gate**: anyone calls `verify_gate(deal_id)`. GenLayer validators fetch
   the Certisyn capability endpoint (and the scorecard for `vro_code`, if
   supplied) inside consensus and must agree on the outcome label.
   - `ADMIT` / `ADMIT_WITH_CONDITIONS` → `GATE_PASSED`: seller delivers via
     `submit_delivery`, buyer `release()`s, or `dispute()`s and the jury
     splits via `resolve_dispute()`.
   - `UNDETERMINED` / `REFUSE` → `GATE_BLOCKED`: buyer `refund_blocked()`.
5. **Never upgrade UNDETERMINED.** A declared coverage domain is not
   verification; only a resolvable COMPLETED determination admits a deal.
   Always surface `could_not_determine` to the user.

Test GEN only on Studionet. No real funds, no mainnet.
