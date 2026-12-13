# Enable required CI on Axiom Dev main

The workflow `.github/workflows/deterministic-checks.yml` has four
deterministic jobs and one **aggregate status check** named `ci-required`.
The aggregate job uses `always()`, depends on all four jobs and fails if
any dependent job is not successful. Adding a fifth required underlying
job means adding it to the aggregate job's `needs` list.

**Confirmed active, 2026-12-13, by direct inspection** (`gh api
repos/ctosullivan/axiom-dev/rulesets/27827763`): a ruleset named
"Protect main - Required CI" (id `27827763`, created 2026-11-22)
targets `~DEFAULT_BRANCH`, blocks deletion and non-fast-forward pushes,
and requires the `ci-required` status check **pinned to
`integration_id: 15368`** (the `github-actions` App — confirmed against
this repository's own recent check-run `app.id` values). `bypass_actors`
is empty and `current_user_can_bypass` reports `"never"` for the
connected identity. This corrects this file's own prior claim that
branch-protection settings could not be read; that limitation no longer
holds, whether because it was resolved or was never accurate to begin
with — not investigated further, since what matters now is the
confirmed current state, not why an earlier note was wrong.

**This is genuine, mechanically enforced merge gating for `main` as a
whole — but it is not oracle independence from the implementing
agent.** `integration_id: 15368` is the shared `github-actions` App
that publishes **every** workflow run in this repository, not a
distinguishing mark of one particular workflow file. An agent with
ordinary write access to `.github/workflows/deterministic-checks.yml`
could edit that workflow to always report `ci-required` as successful,
and the resulting check would carry the identical `integration_id` and
the identical context name — the ruleset cannot and does not
distinguish "the intact, original check" from "a modified workflow
reporting the same name." Pinning to an App ID defends against a
**different** App spoofing the check; it does not defend against the
**same** repository's own workflow being edited by the same identity
the gate is supposed to constrain. This is precisely the gap
`planning/phase-02-stage-2.4a-protected-oracle-design.md` exists to
close for consumers that need stronger assurance than this — ordinary,
single-repository CI gating remains entirely adequate for Axiom Dev's
own documentation/validator checks, which have no untrusted-candidate
threat model.

## One-time setup — already done

This section is now historical: ruleset `27827763` (above) already does
what the five steps below describe. Kept here, unchanged, so the
confirmation above has a record of what it is confirming — not as a
remaining task.

1. Open the Axiom Dev repository on GitHub, then **Settings →
   Branches → Add branch protection rule** (or use a ruleset under
   **Settings → Rules → Rulesets**, if available).
2. Target exactly the `main` branch; require a pull request before
   merging and require status checks to pass.
3. Once `ci-required` has appeared on at least one current PR run,
   select the **exact** status-check name `ci-required` from GitHub's
   checks list. If an Actions app source is offered, select GitHub Actions.
4. Enable protection against direct pushes/bypass by administrators if
   desired and supported. For a solo-maintainer repository, do **not**
   require one *human approval review*: GitHub will not let you approve
   your own PR. Keep manual merge acceptance in `AGENTS.md` instead.
5. Save, then inspect the actual settings and PR merge box to verify that
   the check is **required**, not merely displayed.

If the status check is unavailable in the UI, run the PR's workflow once,
verify the exact job name shown, then revisit the rule. Do not invent a
status-check name or mark this setup complete before inspection.

## Verification from the Raspberry Pi

```bash
cd ~/projects/axiom-dev
gh auth status
gh pr checks 4
gh api repos/ctosullivan/axiom-dev/branches/main/protection
gh api repos/ctosullivan/axiom-dev/rulesets
```

The protection API may return 404 when no branch rule is configured or
403 when the authentication lacks administrative permissions; the
*classic* branch-protection endpoint (`.../branches/main/protection`)
in fact returns 404 for this repository even now, because protection
here is configured as a **ruleset**, not a classic branch-protection
rule — the two are separate GitHub mechanisms, confirmed by direct
query on 2026-12-13, and only `.../rulesets` returns the active rule.
Checking only the classic endpoint and treating its 404 as "no
protection configured" would itself be a reconciliation error. Record
the actual required check, source, date and verification evidence in
the PR.

To prove that protection **blocks** failures, create a disposable PR
branch with a deliberately failing check (for example a temporary tracked
Markdown file with trailing whitespace), observe `ci-required` fail and
GitHub block merge, then remove the negative fixture on that branch.
Never introduce the failing fixture on `main`. A green PR alone does not
prove enforcement.

## What is and is not gated

- **Mechanically gated, confirmed active 2026-12-13:** policy-evaluator
  tests, axiom-validator tests, governed-document validation and
  trailing whitespace (collectively via `ci-required`, ruleset
  `27827763`) — merges to `main` are genuinely blocked without a
  passing check from the current head SHA, with zero bypass actors.
- **Advisory:** native Codex GitHub review, human approval, factual
  correctness of semantic claims and documented review iterations.
- **Not established by anything above, and not claimed:** independence
  between the party implementing a change and the party controlling
  whether that change passes — `ci-required`'s own workflow file lives
  in this same repository, editable by the same identity it is meant
  to constrain. See the oracle-independence note above and
  `planning/phase-02-stage-2.4a-protected-oracle-design.md` for when
  a consumer actually needs that stronger property.
- **Never infer:** that a Codex review of an old commit covers a new head,
  that a completed workflow means required checks are configured, or that
  GitHub's own green check replaces independent judgement.

Now that the rule is independently confirmed active (above),
`ci-required`'s enforcement class (`docs/knowledge-placement.md`'s
six-level scale) is **5 — mechanism enforced as a required merge
condition, blocking** — not the previously recorded **4 (mechanism
executed by CI, blocking nothing)**. Corrected in both this file and
`docs/knowledge-placement.md` in this round, 2026-12-13. See
`AGENTS.md` §§11, 13–14.
