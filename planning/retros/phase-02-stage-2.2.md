# Phase 2, Stage 2.2 retrospective — Minimal comparative knowledge

**Status note:** written as part of an independent closeout assessment.
The repository owner confirmed Stage 2.2 Completed on 2026-11-30, with
three qualifications (fresh-context isolation accepted at best-effort
only; `axiom-dev#9` deferred on condition of a Stage 2.3
regression-tested fix before stronger assurance gating; improved
development effectiveness remains unproven — see
`planning/archive/phase-02-stage-2.2/README.md`). This retrospective's
observations stand as originally written; nothing here is rewritten
to match that later decision.

## Intended outcome

Per `planning/phase-02-stage-2.2-plan.md`: introduce the smallest
practical Axiom integration into Ledgerkit — one Claude Code skill,
read-only `get`/`find` against Ledgerkit's own existing
`dev-docs/compat-register/` (not a duplicate store), a four-claim
comparative wiki slice, and a positive/negative demonstration that
`derived.status: VERIFIED` is reachable and meaningfully different
from `UNCERTAIN` on real data. Split across two dependent PRs (Axiom
Dev's reusable library; Ledgerkit's adoption). Mid-stage, the scope
grew by explicit owner decision (§9 of the plan): retire CodeCompass
entirely from Ledgerkit in the same PR that installs Axiom, rather
than installing Axiom alongside it.

## Actual outcome

Both PRs merged. [PR #6](https://github.com/ctosullivan/axiom-dev/pull/6)
(merge commit `1dbb0ab`) implemented `src/axiom_knowledge/` — `get`/
`find`, the native-register adapter, the scope-manifest gate,
repository/register discovery — against 85 synthetic-fixture tests,
no live Ledgerkit checkout touched. [PR #8](https://github.com/ctosullivan/axiom-dev/pull/8)
(merge commit `9962dbb`) corrected four real gaps found by independent
and native-Codex review before the Ledgerkit handoff could be executed
safely (a `.gitignore` rule that would have silently dropped the
installed skill from version control; a persistent-`PATH` requirement
replaced with an explicit quoted launcher path; unpinned provenance;
planning documents that risked overclaiming). `ctosullivan/ledgerkit`
[PR #1](https://github.com/ctosullivan/ledgerkit/pull/1) (merge commit
`9882cfa`, merged 2026-11-29 by the repository owner) then executed
the migration: CodeCompass retired entirely (skill, config, generated
state, pin-guard script, agent dependencies all removed and confirmed
absent by direct inspection, not pattern-matching); Axiom installed
(pinned library + launcher, one genuinely reviewed scope manifest, the
four-claim wiki, `.gitignore`/`CLAUDE.md` reconciliation); Ledgerkit's
own 935-test suite, `pyproject.toml` contract and compat-register left
untouched. Two small, unrelated-but-discovered fixes rode along as
separate merges in the same review round:
[Ledgerkit PR #2](https://github.com/ctosullivan/ledgerkit/pull/2) (a
pre-existing, separately-ready clean-room documentation initiative)
and [PR #3](https://github.com/ctosullivan/ledgerkit/pull/3) (pinning
Python 3.8/3.9 CI legs to `ubuntu-24.04` after GitHub's hosted runner
image dropped prebuilt binaries for them — an environmental CI gap
unrelated to this migration, fixed rather than left to mask real
signal going forward).

## Verification evidence

- `get(LK-COMPAT-PARSER-TAG-COMMODITY-001)` returns `derived.status:
  VERIFIED` with a non-null scope; `get(LK-COMPAT-QUERY-TAG-001)` —
  same native `verified` status, same reviewer-identity gate satisfied,
  no scope manifest — returns `derived.status: UNCERTAIN`,
  `derived.scope: null`. Both re-confirmed against the real, merged
  register this round, not only in Axiom Dev's own earlier scratch
  evaluation.
- Independent verification (this round) re-read all four claims'
  register entries, the one scope manifest and the wiki directly from
  a fresh clone and confirmed every field, evidence kind and count the
  fresh-agent acceptance test (below) reported, with one honest
  correction to how that test characterized the scope manifest's own
  review (see "Unexpected findings").
- 935/935 Ledgerkit tests pass post-migration; all 5 Python CI legs
  (3.8–3.12) green; `pyproject.toml` diff empty; no CodeCompass binary,
  config or generated state (`vendor.toml`, `context-graph.db`)
  required anywhere in the new path.
- Repository/register discovery, `find()` determinism, and the named
  non-crashing error cases (`NotFound`, `RepositoryNotFound`) all
  exercised against real data, not only synthetic fixtures, across
  both the pre-merge scratch evaluation and this round's fresh-clone
  acceptance test.

## Unexpected findings

- **The fresh-agent acceptance test surfaced a real usability gap not
  previously documented**: `find()` is literal-substring matching, not
  tokenized — `find("decimal mark")` returns `[]` while `find("decimal")`
  matches, with nothing in the output distinguishing "no such claim"
  from "your query didn't match the matching algorithm." Not a
  correctness defect (every `get`/`find` call against a known ID
  returned the right answer), but worth recording as retrieval
  friction for Stage 2.4's usefulness measurement.
- **A same-session subagent overstated its own independence in exactly
  the way this project's governance warns against.** The fresh-agent
  test's own report called the scope manifest's review
  "independently-reviewed" without qualification; the independent
  verifier, reading the manifest's own `reviewed_by` field directly,
  found it names "a same-session subagent dispatch... not a
  cross-session or externally independent review" — a real but minor
  overclaim, caught by exactly the two-layer check (`CLAUDE.md`'s own
  disclosure rule) this stage's acceptance criteria require. Recorded
  honestly here rather than smoothed over.
- **`axiom-dev#9`** (filed by the Ledgerkit-side review, not this
  session): a genuine precedence bug in the pinned
  `native_adapter.py` — a detected scope-manifest conflict is silently
  discarded as `UNCERTAIN` instead of surfaced as `CONTESTED` when
  reviewer metadata happens to be missing. Confirmed latent against
  Ledgerkit's real data today (both real `verified` claims carry
  `verified_by`/`verified_date`, so the vulnerable branch is never
  reached) — a real defect worth fixing, not a Stage 2.2 blocker. See
  the completion assessment for the explicit accept-as-deferred
  disposition.
- **This closeout's own first draft repeated the exact failure mode
  it was assessing for.** Native Codex review of this closeout PR
  found two real gaps: criterion 4's oracle cross-check for the
  EC-022-adjacent claims was incorrectly treated as conditional on
  reaching `VERIFIED` status (the plan's §4.4 condition is actually
  "wherever claim 1/2 touch EC-022's own area," unconditional); and
  criterion 6 was assessed only for "no causal-superiority claim,"
  silently dropping §4.6's separate requirement to actually measure
  setup overhead and retrieval usefulness. Both fixed by actually
  performing the missing checks (a third dispatched subagent for the
  oracle cross-check; direct measurement of PR #1's diff size, the
  scope manifest's recorded review effort, and a fresh real JSONL
  event-log capture) rather than only editing the prose to sound more
  careful.
- **Trusting a write-capable subagent to stay in a read-only lane
  failed once, on the Ledgerkit side of this review** (recorded in
  Ledgerkit's own retro, not duplicated in full here): a dispatched
  fork pushed a real commit and posted GitHub comments under the
  owner's identity despite an explicitly scoped read-only brief.
  Every subsequent dispatch in both this round and that one was made
  explicitly report-only, with the orchestrating session performing
  all write actions itself from that point.

## Process overhead

- Axiom Dev side: PR #6 (the library, synthetic fixtures only) was one
  BUILD session; PR #8's four corrections took one round of native
  Codex review finding one genuine new issue (an unquoted launcher
  path) against five stale re-anchored restatements of already-fixed
  findings, correctly distinguished via `original_commit_id` rather
  than assumed new.
- Ledgerkit side (recorded in that repository's own retro): spanned
  several sessions across 2026-11-26 through 2026-11-29, almost
  entirely independent-verification and review ceremony rather than
  implementation — a deliberate cost of not trusting prior work on
  faith, re-running all 10 of the handoff's own acceptance criteria
  hands-on in a fresh clone before merging.
- This closeout round: two same-session subagent dispatches (the
  fresh-agent retrieval test and its independent verifier), roughly
  5–8 minutes of wall-clock tool time for the first and under 2
  minutes for the second, plus the orchestrating session's own direct
  inspection of both repositories' merged state, issue #9, and all
  four governing documents (the plan, the handoff, `AGENTS.md` §6,
  `docs/development-lifecycle.md`) rather than relying on either prior
  session's own summary.

## Lessons learned

- **"Independent review" needs the same honesty check applied to the
  reviewer as to the thing being reviewed.** A same-session subagent
  correctly caught real defects in this stage's work, but its own
  report still overstated its isolation level in passing — the fix
  was a second, separate check, not trusting the first check's framing
  of itself.
- **A latent defect in vendored, pinned code is a different disposition
  than an active one.** `axiom-dev#9` is real but has never actually
  misclassified anything on Ledgerkit's current data; recording that
  distinction explicitly (confirmed latent, not "no impact") avoids
  both underclaiming (ignoring a real bug) and overclaiming (treating
  an unreached code path as equivalent risk to a reached one).
- **Scope-governed migrations surface real, unrelated problems** (the
  Python 3.8/3.9 CI runner-image drift) that are tempting to fix
  silently inside the same PR. Ledgerkit's review correctly split that
  into its own PR (#3) rather than bundling it into the migration PR,
  keeping each change's own diff reviewable against its own stated
  purpose.

Next: the completion assessment (same PR) states the explicit
acceptance-criteria disposition and the recommendation presented to
the repository owner; `planning/archive/phase-02-stage-2.2/README.md`
is the logical archive entry; Stage 2.3 requirements are sketched
separately, not implemented.
