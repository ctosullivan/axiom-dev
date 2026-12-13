# Stage 2.4a design — protected independent oracle standard

**Status: Proposed architecture, not authorised, not implemented.**
This document specifies the problem, evaluates alternatives, and
recommends a minimum architecture — it is not an implementation-ready
BUILD plan. Per `AGENTS.md` §2/§11, a future focused plan for this
stage, independently reviewed and explicitly human-approved, is
required before BUILD starts; this document's existence does not
grant that. Authorised by
`planning/prompts/009-repository-reconciliation-roadmap-refinement-stage-2.3-planning.md`;
roadmap framing: `planning/phase-02-roadmap-refinement-protected-oracle.md`.

## 1. Problem statement

`AGENTS.md` §6 and `docs/agent-isolation.md` define **review**
isolation: who independently checks whether an implementer's work is
correct, and at what level (prompt-based, fresh-context/best-effort,
mechanically enforced). Every Axiom Dev stage to date has used this
axis. It answers "who looked at the work a second time" — it does not
answer a different question: **who controls the record that work is
checked against.**

For Ledgerkit, that second question has not mattered much in practice:
a claim's `derived.status` is a semantic judgement a human/independent
agent makes by reading evidence, not something the implementing agent
can mechanically force to a particular value, and `axiom_knowledge`
has no write path at all (`planning/phase-02-knowledge-api-design.md`
§5). There is no "candidate code" to tune against a known expected
answer in the way a test suite can be gamed.

A candidate second consumer, provisionally named ShinyLab (a headless
Pokémon FireRed/LeafGreen emulator-automation project targeting
Raspberry Pi ARM64, reusing PokéBot Gen3/Agent Indigo/Pokémon
Suite/mGBA/PokéFinder), changes this. Its correctness claims are of
the form "this candidate implementation produces game-state transition
X given deterministic input sequence Y" — directly, mechanically
checkable, and therefore directly exploitable: an implementing agent
with write access to the fixtures, expected results, comparison logic
*and* the CI workflow that runs them can make any candidate pass by
editing any of the four, not just by writing correct code. Procedural
instructions ("don't change the fixtures") do not prevent this; nothing
_mechanical_ currently would stop it, either in general or in this
repository specifically (§5 below demonstrates the exact gap on Axiom
Dev's own, real, already-configured CI).

This is a different failure mode from inadequate review. A fresh,
independent reviewer checking the implementer's claimed test results
is still trusting the implementer's own fixtures and comparison logic —
circular verification, the exact thing `decisions/0004` (Amendment B)
already names as a failure to prevent, just not yet addressed for this
specific shape of candidate/oracle relationship.

## 2. Principles and alternatives considered, at a high level

Per the authorising prompt's complexity budget and `AGENTS.md`'s
existing discipline: prefer the simplest mechanism that demonstrably
closes the gap, not the most sophisticated one available. Three
candidate shapes, evaluated before committing to one:

| Alternative | Verdict | Why |
|---|---|---|
| **Procedural-only** (status quo: instructions not to touch fixtures) | **Rejected** | This is exactly what §1 shows does not hold against an agent that has write access to the thing meant to constrain it. Not a strengthening at all. |
| **Single repository, access-controlled paths** (e.g. a `protected/` directory with restrictive file-level permissions or a pre-commit hook) | **Rejected as primary mechanism** | Git has no native concept of "this path in this repo is read-only to this committer" — any such control is itself a convention enforced by something the same repository's own tooling could be made to skip, and GitHub's path-restriction features (CODEOWNERS review requirements) gate *review*, not *write access* to the branch at all; an implementer who can push to the branch can still push the fixture change, only requiring a reviewer's approval after the fact — see §5's CODEOWNERS finding. |
| **Two repositories, independently controlled** (this document's recommendation) | **Adopted, minimum form** | A GitHub repository boundary is a real permission boundary — a collaborator with write access to repository A has no access to repository B unless separately granted. This is the smallest mechanism that makes "the implementer cannot unilaterally change what it's checked against" literally true, not merely conventionally true. |

A fourth alternative — a hosted, dedicated verification *service*
(a platform distinct from either repository, running comparisons
under its own infrastructure) — is explicitly **not** evaluated as a
serious candidate: it is exactly the kind of "general-purpose CI
orchestration service" / "hosted Axiom platform" the authorising
prompt's complexity budget rules out regardless of assurance benefit,
and GitHub-hosted Actions already provides everything §4 below needs
without standing up anything new.

## 3. Preferred architecture — two repositories

1. **Implementation repository.** Writable by the development agent.
   Contains the candidate implementation and its own, ordinary,
   unprotected CI (linting, unit tests, whatever the implementer finds
   useful for their own iteration — this CI proves nothing to anyone
   else and is not part of the trust boundary).
2. **Protected oracle repository.** A *separate* GitHub repository.
   The implementing agent (and whatever credential it runs under) has
   **no write access** — read access only, or no access at all beyond
   what a public repository grants anyone. Contains:
   - Accepted contracts (what correct behaviour means, in writing).
   - Approved fixtures (golden inputs).
   - Expected outcomes (golden outputs).
   - Reference implementation(s) and pinned dependencies, where a
     reference implementation exists (e.g. hledger for Ledgerkit-style
     comparison, or a known-correct RNG/game-state reference for
     ShinyLab-style comparison).
   - The trusted verification workflow itself (comparison logic,
     enforcement tests, verification policy).
   - An evidence manifest recording every verification run (§7).

The implementing agent may read the oracle repository's public
contents, propose new fixtures or challenge an existing expected
result — but only through the amendment process in §8, which routes
through independent review and the repository owner, never through a
commit the implementer's own credential can make directly.

**Minimum viable version, explicitly stated:** for a project this
small, "protected oracle repository" can be as little as a second,
otherwise-ordinary public GitHub repository holding YAML/JSON fixtures,
a reference-comparison script, and one GitHub Actions workflow — not a
distinct product, service or runtime. This satisfies the complexity
budget's "prefer ordinary files, Git, small scripts" instruction
directly; nothing about the recommendation below requires inventing
infrastructure.

## 4. Execution isolation

Repository separation alone is necessary but not sufficient — it
protects the oracle's *stored* state, not what happens while a
candidate actually runs. A verification workflow that checks out
candidate code and executes it **within a context that can also reach
the oracle's own secrets or write access** reopens the same hole one
level down (the classic "pwn request" pattern: a workflow triggered by
untrusted input that still runs with privileged access — see §5's
citation).

Required execution-isolation properties, in order of what each one
actually buys:

- **Candidate code executes in a disposable, restricted environment**
  — a fresh GitHub Actions runner per verification run, never a
  long-lived or shared machine the candidate could leave state on for
  a later run to inherit.
- **Trusted comparison occurs outside the candidate's control** — the
  comparison step (candidate output vs. golden expected result) must
  run as a step the candidate cannot inject code into or intercept,
  which in GitHub Actions terms means: comparison logic lives in the
  oracle repository's own workflow, not in a script the candidate
  repository supplies and the oracle workflow merely executes.
- **Protected expected results cannot be modified by candidate code**
  — a direct restatement of §3's repository boundary, repeated here
  because it is the property execution isolation must not
  accidentally undo (e.g. by checking the candidate repository out
  *into* the oracle repository's own working tree with write
  permissions, which would hand the candidate exactly the access §3
  denies it at the repository-settings level).
- **Verification credentials are inaccessible to candidate code** —
  any token/secret the oracle workflow uses to publish an authoritative
  result must not be exposed to a step that executes candidate code;
  GitHub Actions environment protection rules (§5) are the standard
  mechanism for this.
- **Candidate output is treated as untrusted data** — parsed, not
  executed; a verification script that `eval`s or imports candidate
  output as code reopens arbitrary-code-execution risk inside the
  trusted context, independent of the repository-boundary question.
- **Authoritative status publication occurs separately from candidate
  execution** — the step that writes "this candidate passed" runs
  after, and independently of, the step that ran the candidate; a
  single monolithic job that both executes untrusted code and then
  self-reports success conflates execution with attestation.
- **Network, filesystem, process and resource access are restricted**
  appropriately to what verification actually requires — GitHub-hosted
  runners already sandbox each job from the host and from other
  concurrent jobs; the main residual risk is *network* egress during
  candidate execution (exfiltrating a secret it should never have had
  access to in the first place, per the point above) and *filesystem*
  scope (the candidate should not be able to write outside its own
  checkout).

**For a simulation-based consumer such as ShinyLab specifically**,
consider a black-box interface: the trusted oracle repository owns the
emulator instance and the authoritative game state; the candidate
supplies only a sequence of controller inputs (or a policy that
produces them), which the oracle executes against *its own* emulator
and compares the resulting state transitions to golden expectations.
This is the simulation-domain instance of "trusted comparison occurs
outside the candidate's control," generalised to a domain where the
candidate's own code must not be the thing producing the observed
game state.

**Explicit non-assumption, per the authorising prompt's own
instruction:** this document does **not** assume any of the named
third-party projects (PokéBot Gen3, Agent Indigo, Pokémon Suite, mGBA,
PokéFinder) can be adopted unmodified into this black-box shape. Each
was built for direct, interactive, often single-actor use, not
necessarily for "accept untrusted input, execute deterministically,
report a result the input-producer cannot influence." Whether and how
each conforms is **ShinyLab's own feasibility question**, out of scope
for this document and not pre-judged here — recorded as an explicit
outstanding uncertainty (§13).

## 5. GitHub enforcement alternatives — verified against current documentation and this repository's actual state

Investigated 2026-12-13. Findings cite GitHub's own current
documentation and, where stated, direct API inspection of
`ctosullivan/axiom-dev` itself — not assumed from general knowledge.

**5.1 — Repository rulesets vs. classic branch protection.**
Rulesets are available on **GitHub Free for public repositories**
(push rulesets are the one exception, limited to paid plans for
private/internal repositories) — confirmed against GitHub's "About
rulesets" documentation. `ctosullivan/axiom-dev` is public. Multiple
rulesets can target the same branch simultaneously, unlike classic
branch protection (one rule per branch); the two mechanisms coexist
and both enforce if both are present. **Confirmed on this repository**:
`gh api repos/ctosullivan/axiom-dev/rulesets/27827763` returns an
*active* ruleset named "Protect main - Required CI," requiring the
`ci-required` status check, blocking deletion and non-fast-forward
pushes, with `bypass_actors: []` and `current_user_can_bypass:
"never"`. The classic endpoint (`.../branches/main/protection`)
returns 404 for the same branch — not because nothing is configured,
but because this repository's protection is a **ruleset**, a distinct
GitHub mechanism from classic branch protection; checking only the
classic endpoint would have wrongly concluded "no protection exists"
(`docs/ci-enforcement-setup.md` records this correction).

**5.2 — Status checks pinned to a specific App.** GitHub's 2021
changelog introduced binding a required status check to a specific
publishing GitHub App (`integration_id`); a check reported by a
*different* app or a bare commit status no longer satisfies the
requirement. **Confirmed on this repository**: the active ruleset
pins `ci-required` to `integration_id: 15368`, which direct inspection
of this repository's own recent check-runs confirms is the shared
`github-actions` App (`app.slug: "github-actions"`) — the publisher of
*every* workflow run in this repository, not a mark distinguishing one
workflow file from another. **This is the single most important
finding of this section, and it directly contradicts a plausible but
wrong assumption** the authorising prompt specifically warned against:
pinning to the GitHub Actions App defends against a *different* App
spoofing the check name; it does **not** defend against the *same*
repository's own workflow file being edited by the identity the gate
is meant to constrain, because that edited workflow would still
report through the identical App and `integration_id`. **A
single-repository ruleset, however strictly configured, cannot by
itself provide oracle independence** — this is the concrete,
repository-grounded demonstration of why §3's two-repository boundary
is necessary, not merely preferred for other reasons.

**5.3 — CODEOWNERS.** Requires review from a named owner before a
matching path can be merged — a *review* gate, not a *write* gate: a
collaborator with push access to the branch can still push the change
to a protected path; CODEOWNERS only blocks the **merge** of a PR
touching that path until the named owner approves, and (per
`AGENTS.md` §11's own existing note, already recorded in
`docs/ci-enforcement-setup.md`) a solo-maintainer repository cannot
require human approval review at all, because GitHub does not let an
account approve its own PR. CODEOWNERS is therefore **not usable as
this standard's primary mechanism for a solo-maintainer repository** —
confirmed against this repository's own existing, already-documented
constraint, not a new finding, but directly relevant to ruling out
CODEOWNERS as sufficient on its own.

**5.4 — Separate development identities and scoped credentials.**
Standard, stable GitHub capability: a second GitHub account, bot
account, or GitHub App installation, each independently grantable
repository-level access. This is the actual mechanism that makes §3's
"the implementing agent has no write access to the oracle repository"
true: the credential the implementing session/agent runs under is
simply never given collaborator access, deploy-key write access, or an
App installation token scoped to the oracle repository. This is
**recommended as the primary enforcement mechanism** — simpler, more
directly aimed at the actual requirement, and requiring no new GitHub
feature beyond ordinary repository permissions.

**5.5 — GitHub Actions environments with required reviewers.**
Secrets stored in an environment are available to a job only once a
required reviewer approves that job's run; GitHub Free/Pro/Team
restrict required reviewers and environment secrets to **public**
repositories (private/internal repositories need Pro/Team/Enterprise)
— both oracle and implementation repositories here are public, so this
applies without a plan upgrade. Useful for §4's "verification
credentials are inaccessible to candidate code": a publishing step
that needs a credential runs behind an environment the candidate's own
job cannot satisfy. The `pull_request_target`-plus-approval-environment
pattern is the documented way to let a workflow see secrets when
triggered by a fork PR without exposing them to the PR's own untrusted
code — and the same source that documents it warns explicitly that
`pull_request_target` without this precaution is the "pwn request"
pattern named in §4; this standard must use the guarded form, never
the bare event. **Not yet configured in this repository** (`gh api
repos/ctosullivan/axiom-dev/environments` returns zero environments) —
recorded as a gap this stage's eventual BUILD would need to close, not
implied to already exist.

**5.6 — Owner-controlled manual oracle workflows.** A workflow
restricted to `workflow_dispatch` (manually triggered) or to a
specific, owner-controlled identity, rather than running automatically
on every candidate push. Strongest against automated gaming, weakest
on turnaround time and automation value; recommended only for the
amendment process (§8), not for ordinary candidate verification, where
it would defeat the point of continuous, independently checked
feedback.

**Distinctions requested by the authorising prompt, stated plainly:**

- **Procedurally independent verification** — a different reviewer
  looks at the work, by convention/instruction. No technical barrier.
  (`docs/agent-isolation.md` level 1.)
- **Independently controlled verification** — a different *identity*
  controls the accepted record (this document's new axis): the
  implementer's credential cannot alter the oracle, enforced by
  repository/credential separation (§3, §5.4), not merely by
  instruction.
- **Technically isolated verification** — the *execution* of candidate
  code cannot reach or influence the trusted comparison or its
  credentials while running (§4; `docs/agent-isolation.md` level 3,
  restated for the oracle-execution case specifically rather than for
  a review dispatch).
- **Mechanically enforced merge or release gating** — a configured
  GitHub rule that actually blocks an action (merge, in this
  repository's existing `ci-required` ruleset) if a required check
  fails — necessary for any of the above to matter in practice, but,
  per §5.2, insufficient **by itself** to provide independent control
  if the gated check's own publisher is shared with the party it is
  meant to constrain.

These four are not a hierarchy where each implies the one before it —
§5.2 is the concrete proof that mechanical gating (the fourth) does
not imply independent control (the second) when the gate and the
implementer share a publishing identity. A standard claiming any one
of these must name which one, and name the actual mechanism, the same
discipline `docs/agent-isolation.md` already requires for review
isolation (`AGENTS.md` §6: "Do not claim strict agent isolation
without naming the enforcement mechanism" — extended here to
authority/execution isolation, not invented fresh).

## 6. Recommended minimum architecture

1. A second public GitHub repository per protected-oracle consumer
   (not one shared oracle repository across unrelated consumers —
   domain-specific oracle logic stays inside its own consumer, per the
   complexity budget's "keep domain-specific oracle implementations
   within their respective consumers").
2. The implementing agent's credential has no write access to it
   (§5.4) — the actual enforcement mechanism, not a convention.
3. Verification runs as a GitHub Actions workflow **in the oracle
   repository**, triggered by a reference to the candidate repository's
   exact commit SHA (e.g. a `repository_dispatch` payload or a
   workflow input naming it) — never a workflow in the candidate
   repository that merely "checks against" oracle files it had to pull
   in with read access, which would still execute inside the
   candidate's own, implementer-controlled job context.
4. Publishing credentials for the authoritative verdict sit behind an
   environment-protection rule (§5.5) within the oracle repository's
   own workflow, never exposed to any step that executes candidate
   code.
5. The candidate repository's own `ci-required`-style gate may
   *additionally* require the oracle's published verdict (e.g. via a
   check posted back to the candidate PR, or a required status check
   the oracle repository's workflow reports using *its own* identity,
   distinct from the candidate repository's `github-actions` App
   instance) — this is how §3's independence actually becomes a merge
   gate for the candidate, closing the loop §5.2 shows a single-repo
   gate cannot close alone.

This is deliberately not a new product: two ordinary repositories, one
ordinary cross-repository trigger, one ordinary environment-protection
rule, each a standard GitHub capability confirmed available and
already in some use in this account (rulesets) or trivially available
(environments, separate credentials). No new infrastructure, hosted
service, or framework.

## 7. Oracle revision binding

Reuses this project's existing evidence conventions
(`planning/phase-02-measurement-design.md` §1's JSONL event model;
`evidence/phase-1-log.md`'s "what was measured, what could not be
measured" narrative discipline) rather than inventing a competing
format. A verification record (written by the oracle workflow, in the
oracle repository, as part of its own evidence manifest) states:

| Field | Reuses |
|---|---|
| `candidate_repository`, `candidate_commit_sha` | New — names what was checked |
| `oracle_repository`, `oracle_commit_sha` | New — names what it was checked against, binding the pair exactly, never "latest" (the same discipline `upstream.compatibility_target` already applies, `planning/phase-02-knowledge-api-design.md` §3) |
| `contract_revision`, `fixture_manifest_hash` | New — a content hash (not just a path) so a fixture edited without a corresponding commit is still detectable |
| `reference_implementation_version` | Same pattern as a compat-register entry's `upstream.compatibility_target` |
| `execution_environment` | New — runner image/OS, matching the specificity `docs/ci-enforcement-setup.md` already requires for the exact status-check name/source |
| `workflow_run_id` | GitHub's own, already-existing identifier — not reinvented |
| `tests_passed`/`tests_failed`/`tests_skipped`/`tests_unavailable` | Mirrors `result`'s existing closed vocabulary (`ok`/`error`/`fail`/`unknown`, `planning/phase-02-measurement-design.md` §1) extended with `skipped` (already named by the authorising prompt's enforcement-test 8) |
| `verdict` | `pass`/`fail`/`inconclusive` — never silently collapsed to a boolean, same discipline as `derived.status`'s five-state taxonomy never collapsing to a confidence score (`planning/phase-02-knowledge-api-design.md` §3) |
| `limitations` | Free text — explicit, not omitted when nothing fits the structured fields above |
| `git_revision` (of the oracle workflow's own repository state at run time) | Same field name/purpose as the existing JSONL event model's `git_revision` |

**This never implies a semantic verdict beyond what the oracle actually
checked** — the same non-goal `impacted()` already states
(`planning/phase-02-knowledge-api-design.md` §4: "never sets or
implies a status change" outside what was actually tested). A `pass`
verdict is scoped to the exact candidate/oracle revision pair; a later
candidate commit requires a new record, not a carried-over one.

## 8. Protected oracle amendment process

A legitimate error in a golden fixture or expected result must be
correctable **without** giving the implementing agent unilateral
write access, which would undo §3 entirely for any fixture it
disagrees with:

1. The implementing agent (or any reviewer) opens a proposal — a PR
   against the oracle repository, from a fork or a branch the
   implementer's own credential still cannot push directly to `main`
   of (the oracle repository's own ruleset, mirroring §5.1, enforces
   this), with the counterexample and supporting evidence attached
   (why the current fixture/expectation is wrong, not just that a
   candidate fails against it).
2. Independent review (the same `AGENTS.md` §6 discipline already
   governing every other Axiom Dev change) assesses the counterexample
   against the oracle's own authority (a reference implementation,
   documented specification, or other independently-arrived-at
   ground truth) — never against the candidate's own convenience.
3. The repository owner explicitly approves the amendment before merge
   (`AGENTS.md` §11's existing human-approval-boundary discipline,
   applied to this new artifact type the same way it already applies
   to everything else listed there).
4. The amendment lands as a new commit, never a silent rewrite —
   historical verification records (§7) referencing the prior fixture
   revision remain valid records of what was actually checked at that
   time, per this project's existing supersession-not-erasure
   convention (`resolved_into`/`resolves`, never deleting history).

This is **enforcement acceptance test 11** (§9) — the amendment path
existing and working is itself a requirement, not an afterthought that
could quietly disappear while hardening everything else.

## 9. Enforcement acceptance tests

Per the authorising prompt, demonstrated on a **minimal synthetic
consumer** before any domain-specific (Ledgerkit- or ShinyLab-shaped)
complexity is introduced — mirroring Stage 2.2's own PR 2a pattern of
proving a mechanism on synthetic fixtures before real-data
verification:

1. The development identity cannot modify accepted oracle fixtures —
   demonstrated by attempting a push with that credential and
   observing GitHub reject it (permission denied), not merely
   observing that a convention discourages it.
2. The development identity cannot replace accepted expected outputs —
   same mechanism as 1, same evidence standard.
3. Candidate code cannot alter trusted verification logic during
   execution — demonstrated by a candidate that attempts to write to
   the verification script's own path during its run, observed to
   fail or to have no effect on the actually-executed comparison
   (because the comparison step is not the step the candidate's write
   access, if any, could reach — §4).
4. Candidate code cannot access protected publishing credentials —
   demonstrated by a candidate that attempts to read the relevant
   environment variable/secret during its own execution step and
   observes it absent (§5.5's environment-protection boundary).
5. Modifying implementation-side CI cannot bypass the authoritative
   gate — demonstrated by editing the candidate repository's own
   workflow to always report success, and observing that this does
   **not** change the oracle repository's independently published
   verdict (the concrete test of §5.2's finding, applied constructively
   rather than just cited).
6. A fabricated successful candidate result is rejected — a candidate
   that writes a locally-fabricated "pass" record (e.g. editing its
   own output file to claim success without actually running
   correctly) does not produce a corresponding record in the oracle's
   own evidence manifest; the oracle's manifest is the only
   authoritative one, per §7.
7. A successful result for an obsolete commit is rejected — a stale
   verification record naming an earlier candidate SHA does not
   satisfy a check against the current SHA (mirrors
   `AGENTS.md` §14 step 4's existing "earlier successful SHA" rule for
   ordinary CI, extended to this new gate).
8. Missing, skipped or failed mandatory verification prevents
   acceptance — a run that errors, times out, or reports
   `tests_unavailable` must not default to `verdict: pass`.
9. An intentionally defective candidate fails the independent oracle —
   a deliberately wrong reference candidate, included in the test
   fixture set itself, must produce `verdict: fail`.
10. A correct candidate passes — the positive control; without it,
    tests 1–9 could all be satisfied by a gate that simply never
    passes anything, which is not the property being demonstrated.
11. Legitimate, independently authorised fixture amendments remain
    possible — §8's process, exercised end-to-end at least once on the
    synthetic consumer, confirms the gate is not accidentally
    permanent/unamendable.

**Not made universally mandatory**, per the authorising prompt's own
instruction: property-based tests, private holdout scenarios and
mutation testing are each a legitimate way to *strengthen* tests 6–10
beyond example-based fixtures, worth adopting **where a specific
consumer's own cost/benefit justifies it** (a mutation-testing pass
over the comparison logic itself, for instance, where that logic is
complex enough for a mutant to plausibly survive undetected) — not
required of every future protected-oracle consumer regardless of its
actual risk profile.

## 10. What this explicitly is not

No general-purpose CI orchestration service, hosted Axiom platform,
graph database, vector-retrieval system, autonomous reconciliation
service, or multi-agent orchestration framework — none of §3–§9 above
requires any of these; every mechanism named is either a standard
GitHub repository/credential/environment feature or an ordinary script
and YAML file. No complete ShinyLab implementation and no Axiom Assure
experimental platform are produced or required by this document.

## 11. Non-goals

- Deciding whether ShinyLab is built at all — that remains a separate,
  later decision (`planning/phase-02-roadmap-refinement-protected-oracle.md`).
- Changing Stage 2.3's own scope — Stage 2.3's integrity checks (record
  correctness) and this document's authority/execution isolation are
  different problems with different mechanisms; this document does not
  fold into or replace
  `planning/phase-02-stage-2.3-implementation-plan.md`.
- Mandating protected-oracle infrastructure for Ledgerkit or any
  consumer without a candidate/oracle relationship exploitable in the
  way §1 describes — Ledgerkit's existing single-repository CI remains
  adequate for Ledgerkit's own actual threat model.
- Configuring any actual GitHub ruleset, environment, credential or
  repository — this planning round is not authorised to change
  repository settings (`planning/prompts/009-...md` §3), and makes no
  such change.

## 12. Outstanding uncertainties, named explicitly rather than assumed away

- Whether any of PokéBot Gen3, Agent Indigo, Pokémon Suite, mGBA or
  PokéFinder can be adapted to the black-box interface in §4 without
  modification disproportionate to the value gained — unresearched
  beyond confirming these are real, existing open-source projects;
  investigating their actual codebases is ShinyLab's own feasibility
  work, not this document's.
- Whether cross-repository `repository_dispatch` triggering (§6 point
  3) is the right mechanism versus, say, the oracle repository polling
  the candidate repository's commits, or a GitHub App that mediates
  between the two — all are standard capabilities; which is simplest
  in practice depends on specifics this document does not yet have
  (how often verification should run, whether the candidate repository
  is public, rate limits).
- Whether GitHub Enterprise-only features (referenced in some of the
  documentation found during §5's research, at Enterprise Server
  version numbers, not confirmed against the current Enterprise Cloud
  docs) differ from what is actually available on
  `ctosullivan/axiom-dev`'s plan — §5's findings were cross-checked
  against this repository's own live API responses specifically to
  avoid this risk, but a future BUILD-readiness pass should re-verify
  immediately before relying on any feature not already demonstrated
  active on this account.

## 13. Approval gates

1. This document, independently reviewed, is not itself implementation
   authorisation (`AGENTS.md` §2).
2. A future, implementation-ready Stage 2.4a plan — naming the actual
   synthetic consumer fixtures, the actual oracle-repository name/
   location, and concrete workflow YAML — requires its own independent
   review and explicit human approval before BUILD (`AGENTS.md` §11).
3. Any actual GitHub repository, credential, environment or ruleset
   change requires separate owner action; this planning round does not
   perform or request any such change.
4. ShinyLab's own adoption (Stage 2.6) requires separate owner approval
   and its own focused plan, independent of whether this document's
   architecture is accepted.

Next: `planning/phase-02-stage-2.3-implementation-plan.md` (the
unrelated, already-scoped next BUILD increment);
`planning/phase-02-roadmap-refinement-protected-oracle.md` (sequencing
rationale); [active roadmap](ROADMAP.md).
