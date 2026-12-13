# CourtGate — verify before you pay

**Internet Court × Certisyn × GenLayer** · Mission 101 Partner Demo Lab entry

Agents can pay each other. What they cannot do is check whether the claim a
deal stands on was ever independently verified — or settle it when delivery
is contested. CourtGate wires both halves into one escrow:

1. **Certisyn** (Internet Court stack, layer 6 pre-transaction verification)
   publishes what it can verify, and resolves determinations, over a public
   API — no key, no account.
2. **GenLayer** validators fetch that partner API *inside consensus* and
   judge the gate under Certisyn's own four-outcome rules.
3. The escrow only activates on `ADMIT` / `ADMIT_WITH_CONDITIONS`.
   `UNDETERMINED` is never upgraded: a declared coverage domain without a
   resolvable `COMPLETED` determination blocks the deal and the buyer refunds.
4. If delivery is disputed after the gate, the same validator jury
   adjudicates the evidence and splits the escrow — the Internet Court
   pattern, GenLayer as the chosen judge.

## Partner API calls (real, keyless)

| Call | Where it enters |
|---|---|
| `GET https://certisyn.com/api/v1/verification/capability` | App pre-check (`app/partner_check.mjs`) **and** fetched by GenLayer validators inside `verify_gate()` |
| `GET https://certisyn.com/api/v1/registry/search?q=<counterparty>` | App pre-check: is the counterparty in Certisyn's public registry, with what verdict |
| `GET https://certisyn.com/api/v1/public/scorecard/<vro_code>` | Fetched by validators inside `verify_gate()` when the seller supplies a determination code |

## Live proof (Studionet, chain 61999)

Contract: `0xAcD2e642b7c39Ad3452f9B5f45E83fC4889C7650`
Runner: py-genlayer v0.4 (pinned `kzybg95x…`)

Two real deals ran end-to-end (full hashes in `deploy/deployment.json`):

- **cg-1** — reliance *"the orbital node was in the orbit its telemetry
  claims"*, domain `orbital` (declared, established), **no determination
  code**. Validators fetched the capability endpoint and returned
  **UNDETERMINED** — *"No determination code was supplied, so no completed
  verification covering the orbital node claim is available."*
  Escrow blocked, buyer refunded in full.
- **cg-2** — reliance *"the seller agent's code is bug-free"*, domain
  `code_quality` (not declared). **UNDETERMINED**, blocked, refunded.

That is the point: the gate refuses to launder an unverified claim into a
payment, and it says exactly what it could not determine. The `ADMIT` path
(delivery → release, and dispute → jury split) is covered by direct-mode
tests with the partner API mocked, because a real `COMPLETED` determination
is issued through Certisyn's supervised intake, not self-serve.

## Reproduce

```bash
npm install            # genlayer-js
node app/partner_check.mjs "Acme Corporation" orbital   # partner call only
# deploy + exercise (needs a Studionet-funded key in ~/.genlayer/wallet.json,
# or adapt the path): test GEN only, no real funds
node deploy/deploy_and_exercise.mjs
```

Tests (direct mode, partner web + LLM mocked):

```bash
pip install -r requirements.txt
python -m pytest tests -q   # 4 passed
```

`SKILL.md` packages the same flow as an agent skill others can run.

## Layout

- `contracts/court_gate.py` — the Intelligent Contract (gate + escrow + jury)
- `app/partner_check.mjs` — Certisyn capability + registry pre-check
- `deploy/deploy_and_exercise.mjs` — deploy and run both demo deals
- `deploy/deployment.json` — addresses, tx hashes, gate verdicts
- `tests/direct/` — gate block/refund, admit/release, dispute split, gate-once
- `video/` — 45s demo (see `SUBMIT-PASTE.md` for the entry fields)

## Honest limits

- Studionet deployment; Clarke/Bradbury needs faucet GEN.
- No real `ADMIT` on-chain yet: determinations are issued by supervised
  intake (days), so the live demo proves the blocking half with real partner
  data and the admitting half in tests. Nothing here claims Certisyn verified
  a counterparty — only a resolvable determination is a determination.
