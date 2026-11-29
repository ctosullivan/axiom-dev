# Phase 2, Stage 2.2 — Minimal comparative knowledge archive

## Status and accepted scope

**Completed, by explicit repository-owner decision on 2026-11-30**,
subject to three qualifications the owner recorded at approval time,
preserved verbatim below rather than absorbed into the prose as if
no condition attached:

1. The fresh-context acceptance demonstration (criterion 4 below) is
   accepted **at best-effort isolation only**. The migration
   handoff's own stronger criterion C.3 — "a genuinely new Claude
   Code session, not the implementing session re-describing its own
   work" — was **not** demonstrated by either this closeout or
   Ledgerkit's own implementation PR, and must not be read as passed
   under that stricter interpretation.
2. [`axiom-dev#9`](https://github.com/ctosullivan/axiom-dev/issues/9)
   is accepted as a known, deferred correctness defect, **on the
   condition that it receives a regression-tested fix in Stage 2.3
   before any stronger assurance gating is placed on `derived.status`.**
   It does not block this stage's completion; it does block treating
   Stage 2.3's eventual output as trustworthy until fixed.
3. All other limitations and evidence disclosures below are
   preserved as recorded, including that improved development
   effectiveness remains unproven.

Both constituent PRs are merged: Axiom Dev
[PR #6](https://github.com/ctosullivan/axiom-dev/pull/6) (merge commit
`1dbb0ab`, the reusable `get`/`find` library) and
[PR #8](https://github.com/ctosullivan/axiom-dev/pull/8) (merge commit
`9962dbb`, four corrections to the Ledgerkit migration handoff found
by independent and native-Codex review). `ctosullivan/ledgerkit`
[PR #1](https://github.com/ctosullivan/ledgerkit/pull/1) (merge commit
`9882cfa`, merged 2026-11-29 by the repository owner) executed the
CodeCompass-retirement/Axiom-adoption migration itself. The accepted
scope matches `planning/phase-02-stage-2.2-plan.md`'s own, as amended
by its §9: the `get`/`find` slice of the knowledge API against
Ledgerkit's real compat-register, a four-claim comparative wiki, one
genuinely reviewed scope manifest, and CodeCompass's complete
retirement from Ledgerkit's active tree — **not** `related`/`impacted`
(Stage 2.3), **not** native-register identity/reference integrity
checking (also Stage 2.3, a known gap, see "Limitations and deferred
work"), and **not** any claim that this demonstrates improved
development effectiveness (unproven, requires Stage 2.4+ dogfooding).

## Canonical record

- [Stage 2.2 plan](../../phase-02-stage-2.2-plan.md) — the two-PR
  split, the four named real claims, the independent acceptance
  criteria (§4), negative tests (§5) and the CodeCompass-retirement
  amendment (§9) authorizing the Ledgerkit migration handoff.
- [Ledgerkit migration handoff](../../phase-02-ledgerkit-codecompass-migration-handoff.md) —
  the self-contained removal/adoption specification executed by
  Ledgerkit's own orchestrator, including its four final corrections
  (A1–A4) and exact provenance pinning.
- [Retrospective](../../retros/phase-02-stage-2.2.md) — achievements,
  overhead, review findings and lessons learned for this stage.
- [Axiom Dev PR #6](https://github.com/ctosullivan/axiom-dev/pull/6),
  [PR #8](https://github.com/ctosullivan/axiom-dev/pull/8), and
  [Ledgerkit PR #1](https://github.com/ctosullivan/ledgerkit/pull/1) —
  each PR's own native-Codex review thread is this stage's independent
  review record; not duplicated into `planning/phase-02-planning-review.md`,
  which covers Stage 2.1's own rounds specifically.
- [Stage 2.1 oracle evidence](../../../evidence/phase-2-stage-2.1-oracle/README.md) —
  this stage's two EC-022-adjacent wiki claims
  (`LK-COMPAT-CHECKASSERTIONS-001`, `LK-COMPAT-DECIMALMARK-001`) were
  cross-checked against it directly by a separately dispatched
  independent reviewer this round (found by native Codex review of
  this closeout itself: the plan's §4.4 requirement to check the
  oracle "where claim 1/2 touch EC-022's own area" is not conditional
  on derived status, and an earlier draft of this entry incorrectly
  treated it as such). **Both confirmed**: `LK-COMPAT-CHECKASSERTIONS-001`'s
  stated exclusion of "balance assignments (implied-amount inference
  from a bare assertion)" is the evidence-backed call, not an
  arbitrary one — oracle rows 1 and 3 show hledger handling that exact
  input cleanly while Ledgerkit currently crashes (row 1) or silently
  corrupts data (row 3), confirming it is a real, currently-unresolved
  divergence correctly excluded from this claim's own coverage.
  `LK-COMPAT-DECIMALMARK-001`'s stated relation to "the comma/period
  distinction EC-022's own fixture matrix depends on" also confirmed —
  the oracle's comma-decimal rows (3, 5, 6, 7, 8) each carry an
  explicit `decimal-mark ,` directive, and that axis is what produces
  EC-022's two distinct observed failure symptoms (crash vs.
  corruption), not a cosmetic variation.

## Decisions and contracts

- [ADR 0008](../../../decisions/0008-template-first-knowledge-identity-and-experiment-sequencing.md)
  sets the Phase 2 direction this stage executed against; this stage
  changes sequencing and scope (the CodeCompass-retirement amendment),
  not that architectural decision.
- The cross-cutting Phase 2 designs this stage built against remain
  **in active use, not archived**: [adoption design](../../phase-02-adoption-design.md),
  [knowledge API design](../../phase-02-knowledge-api-design.md),
  [measurement design](../../phase-02-measurement-design.md).
- CodeCompass's retirement itself is recorded as a decision in
  Ledgerkit's own `knowledge/DECISIONS.md` (dated 2026-11-26) — that
  repository's own governance, not duplicated here.

## Independent acceptance-criteria assessment

Against `planning/phase-02-stage-2.2-plan.md` §4, re-verified this
round directly against the merged repositories, not inferred from
either implementing session's own summary:

1. **Positive `VERIFIED` demonstration — PASSED.**
   `get(LK-COMPAT-PARSER-TAG-COMMODITY-001)` returns `derived.status:
   VERIFIED` with a non-null scope, confirmed by direct inspection of
   the merged register and scope-manifest files.
2. **Negative `UNCERTAIN` contrast — PASSED.**
   `get(LK-COMPAT-QUERY-TAG-001)` — same native `verified` status and
   reviewer-identity gate, no scope manifest — returns `derived.status:
   UNCERTAIN`, `derived.scope: null`. Confirmed the only input
   difference between the two claims is the scope manifest's presence.
3. **`find()` determinism — PASSED**, including a real, previously
   undocumented friction finding: `find()` is literal-substring
   matching, not tokenized, so a reasonable multi-word query can
   return `[]` with no signal distinguishing that from "no such
   claim." Recorded as a usability gap for Stage 2.4, not a
   correctness defect.
4. **Fresh-context acceptance test — PASSED, at best-effort isolation,
   disclosed honestly, not strict isolation.** A same-session,
   non-fork subagent with no prior conversation context, working in
   its own fresh clone it had never seen, retrieved all four named
   claims via the installed skill exactly as instructed, correctly
   distinguished native from derived status for each, correctly
   explained claim 3's verified scope and claim 4's missing-manifest
   limitation in its own words, and cited the specific evidence for
   each. A second, separately dispatched same-session subagent then
   independently re-read the authoritative register/manifest files
   itself (not the first agent's restatement) and confirmed every
   reported field, evidence kind and count — while also catching one
   real overclaim: the first agent's report called the scope
   manifest's own review "independently-reviewed" without
   qualification, when the manifest's own `reviewed_by` field names a
   same-session subagent dispatch, not a cross-session or externally
   independent review. **Neither test achieved strict isolation** —
   both subagents were dispatched by the same orchestrating session
   that already knew the expected answers, consistent with `AGENTS.md`
   §6's "best-effort isolation, not strict isolation" category, named
   here rather than asserted as stronger than it was. A third,
   separately dispatched subagent additionally cross-checked claims 1
   and 2 directly against the Stage 2.1 oracle evidence — required by
   §4.4 wherever claim 1/2 touch EC-022's own area, regardless of
   derived status (an earlier draft of this entry incorrectly treated
   that check as conditional on reaching `VERIFIED`; corrected after
   native Codex review of this closeout itself found the gap). Both
   boundaries confirmed — see "Canonical record" above for the detail.
   **This satisfies the Stage 2.2 plan's own §4.4 wording, at
   best-effort isolation only. It does not satisfy the migration
   handoff's separately stated, stronger §C.3 criterion** — "a
   genuinely new Claude Code session, not the implementing session
   re-describing its own work" — which neither this closeout's
   dispatches nor Ledgerkit's own implementation PR achieved; both
   used same-session subagent dispatches only. The repository owner's
   approval of this stage explicitly accepts the weaker,
   actually-demonstrated reading and records the stronger one as
   outstanding (see "Status and accepted scope" qualification 1) —
   not silently reconciled as a pass under the stricter reading.
5. **No write path; native record never altered; `VERIFIED` never
   paired with a null scope — PASSED**, re-checked against the real
   merged implementation and the real claims above.
6. **Setup overhead and retrieval usefulness measured; no
   causal-superiority claim — PASSED**, both halves of §4.6, not only
   the second (an earlier draft of this entry assessed only the
   no-causal-claim half; corrected after native Codex review of this
   closeout found the measurement half unassessed). Measured this
   round, directly: Ledgerkit PR #1's own adoption diff is 36 files
   changed, +1757/−1473 lines (`gh pr view 1 --json files,additions,deletions`,
   isolated from the two unrelated PRs merged alongside it); the one
   scope manifest's review effort is recorded in its own `reviewed_by`
   field as one review pass finding two corrections, both applied
   before finalising; a fresh invocation from a disposable clone this
   round confirmed real `--task-id`-threaded CLI events with the
   required shape (`task_start`, `knowledge_get`, `knowledge_find`,
   `task_accepted`, each with a populated `git_revision`, `null`
   `session_id` as designed, and `knowledge_find`'s
   `result_count`/`returned_claim_ids` telemetry present) — not merely
   assumed from the design. Retrieval usefulness: the fresh-context
   test above took roughly 5–8 minutes end-to-end; its independent
   verifier, under 2 minutes. This stage demonstrates the mechanism
   works on real data and records real construction overhead
   (`planning/retros/phase-02-stage-2.2.md`); it does not and should
   not be read to claim improved development effectiveness, which
   remains unproven pending Stage 2.4+ dogfooding.

**Axiom Dev issue [#9](https://github.com/ctosullivan/axiom-dev/issues/9)**
(a real precedence bug: a detected scope-manifest conflict is silently
discarded as `UNCERTAIN` instead of surfaced as `CONTESTED` when
reviewer metadata is missing) — assessed against the above and found
**non-blocking, explicitly accepted as deferred work, not silently
dismissed**: confirmed latent against Ledgerkit's real register data
today (both real `verified` claims carry `verified_by`/`verified_date`,
so the vulnerable code path is never reached), and orthogonal to all
six criteria above, none of which exercise the missing-reviewer-metadata
branch. Fixing it is not Stage 2.2 scope; it remains open, tracked
upstream. **The repository owner's completion decision (2026-11-30)
accepts this deferral on an explicit condition, not unconditionally:
the fix must land as a regression-tested correction in Stage 2.3
before any stronger assurance gating is placed on `derived.status`**
(see "Status and accepted scope" qualification 2 above; the Stage 2.3
focused plan already scopes this fix at §1 item 3, §2 and §4 item 4).

## Limitations and deferred work

- **Native-register identity/reference integrity checking remains a
  known, confirmed, unresolved gap** (`planning/phase-02-planning-review.md`
  §10, carried forward unchanged from Stage 2.1's own closeout):
  `get()`/`find()` as implemented cannot detect, for example, two
  native compat-register records sharing an ID. This is explicitly
  Stage 2.3 scope, not resolved by this stage.
- **`related`/`impacted` do not exist.** Deferred to Stage 2.3 by the
  plan's own, unchanged decision.
- **Axiom Dev issue #9** (above) is a real, confirmed-latent defect in
  the pinned `native_adapter.py`, accepted as deferred **on the
  repository owner's explicit condition that it is fixed, with a
  regression test, in Stage 2.3 before any stronger assurance gating**
  — not unconditionally closed out, not fixed by this stage itself.
- **Neither acceptance test in this closeout, nor the scope manifest's
  own review, achieved strict cross-session independence** — all were
  same-session subagent dispatches. `docs/agent-isolation.md`'s
  vocabulary and `AGENTS.md` §6's "best-effort isolation" framing
  apply; this is disclosed, not glossed over. **The migration
  handoff's own stronger §C.3 criterion — a genuinely new Claude Code
  session, not the implementing session re-describing its own work —
  was not demonstrated by either this stage or Ledgerkit's own
  implementation PR**; the repository owner's completion decision
  (2026-11-30) explicitly accepts the weaker, actually-achieved
  reading and records the stronger one as a named, outstanding gap,
  not a passed criterion.
- **Development-effectiveness improvement remains unproven.** This
  stage demonstrates the mechanism works correctly on real data and
  records real construction overhead; it makes no claim of causal
  benefit over the retired CodeCompass tooling or any other
  alternative — that question is explicitly Stage 2.4+'s, per
  `AGENTS.md` §6 and ADR 0008.
- **The pre-existing Plan 29 bug-fix backlog and compat-register
  corrections** named in Ledgerkit's own `ROADMAP.md` predate and are
  unrelated to this migration; not this stage's scope.
- **Four git-untracked CodeCompass artifacts** (`vendor.toml`,
  `context-graph.db`, `.claude/skills/codecompass/SKILL.md`,
  `.claude/commands/discovery.md`) remain present in Ledgerkit's real
  working-tree filesystem, outside any PR's diff since they were never
  tracked — the Ledgerkit repository owner's own manual cleanup, not
  something a PR can remove.
- **Three open questions**, named by the migration handoff's own §E
  and not pre-decided by either orchestrator: the pending `ROADMAP.md`
  CodeCompass-upgrade-initiative `[DONE]` confirmation; whether to
  retain the general-purpose clean-room methodology apparatus
  independent of this migration; whether to remove or retain
  CodeCompass-specific historical planning/retro records in
  Ledgerkit's active tree (Ledgerkit's own review chose, this round,
  to retain them — the repository owner's call to revisit, not fixed
  permanently by that choice).

Next: [Stage 2.3 focused plan](../../phase-02-stage-2.3-plan.md)
(deterministic integrity and drift — prepared, not implemented, not
authorised); [active roadmap](../../ROADMAP.md).
