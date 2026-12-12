---
name: code-smell-review
description: Review merge requests (MRs/PRs), diffs, snippets, files, modules, or repositories for the 23 Refactoring Guru code smells; distinguish real maintainability problems from legitimate designs using change scenarios, code evidence, counterexamples and refactoring confidence. Use for code smell audits, design reviews, Divergent Change, Shotgun Surgery, technical debt triage, or explicitly requested review-and-refactor tasks in any language, with Python-oriented examples.
metadata:
  origin: unresolved
  upstream_note: "Imported from code-smell-review.zip without an upstream repository URL"
  imported_at: 2026-12-12
---

# Code Smell Review

Find consequential maintainability problems, not every pattern that resembles a smell. A smell is a hypothesis, not a defect or an automatic mandate to refactor. Prefer existing conventions, cohesive domain models, KISS and YAGNI. Review-only is the default.

## 1. Establish scope and mode

- Accept an MR/PR URL or ID, commit range, diff, repository path, module, file, or pasted code. Resolve the actual revision and instructions (AGENTS.md, architecture and testing conventions); use available repository/MR tools. If unavailable, review supplied material and disclose missing context instead of inventing it.
- For an MR, inspect the actual base/head diff, then full changed definitions, callers, tests and relevant unchanged neighbors. Attribute findings as introduced, worsened, pre-existing, or unknown (if base evidence is missing); distinguish scope from cause and separate unrelated debt. Do not automatically block an MR for pre-existing debt; explain concrete risks aggravated by the MR or release. For a path, review all relevant source files inside it and inspect dependencies/callers as needed, without expanding the edit scope. Exclude generated/vendor code unless explicitly requested.
- For large scopes, inventory files and partition the review by responsibility. Track reviewed, excluded and unreviewed areas. Do not claim full coverage from sampling. Distinguish reviewed with no finding, not applicable, and unassessed (missing context or not reviewed); do not equate absence of evidence with absence of a smell.
- Do not edit, post MR comments, commit, push, or create branches in review-only mode. "Review and refactor/fix" authorizes local edits within scope only; external writes require explicit authorization.

## 2. Gather evidence and classify

Read the five catalog references below for a full audit; for explicitly named smells, read the relevant reference(s). Track coverage by category and relevant files; list individual unassessed smells when missing context affects conclusions. Apply the criteria to functions, modules, closures, records, and functional or procedural code as well as classes.

| Category | Reference |
|---|---|
| Bloaters (5) | [bloaters.md](references/bloaters.md) |
| Object-Orientation Abusers (4) | [object-orientation-abusers.md](references/object-orientation-abusers.md) |
| Change Preventers (3) | [change-preventers.md](references/change-preventers.md) |
| Dispensables (6) | [dispensables.md](references/dispensables.md) |
| Couplers (5) | [couplers.md](references/couplers.md) |

Use metrics (LOC, complexity, parameter counts, fan-out, duplication, co-change) only as candidate generators, never universal thresholds. Inspect semantics, domain invariants, contracts, dependencies, tests, failure paths and evolution. Use existing static analysis where available, but do not install tools or change project configuration just for this review. Search usages, including registration, configuration, reflection and integration boundaries.

For each candidate:
1. Locate exact code at revision/path:line and name the affected symbols.
2. Explain a concrete recurring or foreseeable modification, maintenance task, or comprehension burden. Trace the actual affected steps; distinguish observed history from reasoned scenarios. Do not invent requirements or assume hypothetical expansion.
3. Apply the reference's diagnostic criterion, look for corroborating signals, and test the strongest plausible alternative explanation. Signals are not a mandatory checklist and counterexamples are alternative hypotheses, not automatic exemptions. A DTO, protocol, shared invariant or stable API label alone proves neither a smell nor its absence. Establish the actual contract, ownership, or cost. Static evidence may suffice without Git history when it demonstrates present burden. Separate behavior-rule changes from structural costs.
4. For Change Preventers, include a change matrix with concrete scenarios, drivers, necessary edit sites vs accidental edit sites, impact of missed edits, and original vs proposed topology. Compare leaving it alone against the smallest coherent change. Explain measurable or observable improvement (fewer edit sites, one authoritative rule, fewer implicit states, simpler dependencies), plus new indirection, churn and risks. Do not call something a finding just because an extraction or pattern is possible.
5. Group overlapping symptoms only when they share a root cause and remedy (e.g., repeated variant dispatch causing both Switch Statements and Shotgun Surgery); report distinct causes or necessary fixes separately. Note substantial maintainability issues outside the catalog in a separate section without expanding into a general review unless requested.

### Confidence and decision gates

Assign diagnosis status, confidence, severity, refactoring confidence and decision separately. Use qualitative evidence, not numerical probabilities.

| Diagnosis status | Meaning and diagnosis confidence |
|---|---|
| Confirmed | High: code/contract or observed behavior demonstrates the smell and concrete burden; relevant counterexample ruled out. History is not mandatory. |
| Suspected | Medium or low: plausible smell, but material evidence of burden, ownership or contract is missing. State what would resolve it. |
| Rejected | High: evidence establishes a legitimate design or refutes a necessary diagnostic criterion. Confidence concerns this negative conclusion, not the probability of a smell. |
| Unassessed | N/A: not inspected or insufficient context even to form a supported hypothesis; do not use Rejected. |

Severity for Confirmed findings: high = substantial recurring maintenance cost, broad radius of change or fragile critical contract; medium = material local cost; low = limited concrete cost. Consider actual frequency, criticality, impact and affected consumers, not class size. For Suspected findings label any impact as provisional; use N/A for Rejected/Unassessed. Do not elevate smells to merge blockers without a concrete release/merge risk.

Refactoring confidence rates the **proposed plan**, not proof of successful execution:
- High: concrete net benefit, localized feasible solution, known affected contracts/callers/dependency direction and a sufficient verification plan. Name the target owner and show that the change can legally reach it without violating boundaries. Do not infer these facts merely because a pure function, shared rule, or familiar pattern seems obvious. If source/contract evidence is missing for a material dependency or compatibility question, cap the plan at Medium (Low if critical), even when the diagnosis is Confirmed/High. Explicitly supplied facts can suffice for a narrow change; missing history alone is not a blocker.
- Medium: credible but unresolved equivalence, dependency, migration, scope or benefit.
- Low: critical uncertainty, speculative benefit or likely semantic/architectural regression.
- N/A: no credible refactoring proposed (e.g., Rejected or Unassessed).

| Decision | Gate |
|---|---|
| Refactor | Confirmed, high refactoring confidence and net benefit; recommend only in review mode, apply only with authorization and the quality gate. |
| Investigate | Suspected or Confirmed with unresolved actionable evidence; specify the next check. |
| Keep | Rejected or even Confirmed if fix cost outweighs benefit; explain why. Do not present incomplete analysis as Rejected. |
| Defer | Credible problem/remedy but required verification, authorization for an expanded scope, compatible contract or acceptable risk is unavailable; state the blocker/condition for reconsideration. |
| N/A | Unassessed; no remediation decision justified. Identify missing coverage when relevant. |

Report separate execution status (Not attempted / Verified / Unverified / Failed) when edits are requested. Never imply that high plan confidence means that tests passed.

### Select checks by risk

Use [verification.md](references/verification.md) when assessing test gaps, validating a recommendation experimentally, or applying a change with behavioral or performance risk. Choose only checks relevant to the finding. For review-only requests, preserve the worktree and propose any mutations or patches without applying them. An explicit experiment request permits disposable isolated comparisons within scope.

- For changes affecting multiple paths or contracts, compare the baseline and candidate on the same inputs, including observable errors, ordering and side effects.
- For a credible missed-edit risk, consider a targeted mutation in an isolated copy. Distinguish a demonstrated gap in specific tests from a suspected gap or an inconclusive mutation.
- For a hot path or performance contract, compare representative repeated measurements against baseline and report variability. Skip unnecessary benchmarks.
- Record how each claim was established. Inspection can support a strong diagnosis. Experimental results strengthen only the claims they test. Neither passing tests nor a surviving mutation alone establishes the value of a refactor.

## 3. Return an actionable review

Report in the user's language, ordered by impact, then confidence. Cite code with exact paths and lines (or snippet symbols when unavailable). For each supported finding give:

- ID, primary smell, diagnosis status and confidence, severity (or provisional / N/A), refactoring confidence, decision; MR attribution when relevant.
- Location and concrete evidence (affected callers/rules/change scenarios).
- Consequence and why the plausible counterexample does not apply.
- Minimal recommendation, affected files/symbols, trade-off and what stays unchanged.
- Verification basis for each material conclusion (inspection, reproduced, supplied report or proposed check). State acceptance criteria, actual results and relevant limitations. Identify concrete test gaps separately, including the missing assertion. Distinguish coverage of existing behavior from evidence that the recommendation improves maintenance.

Include scope/revision, counts by diagnosis status for reported candidates, prioritized refactor decisions, significant Keep/Investigate/Defer cases and coverage (including unassessed areas); do not count rejected or unassessed candidates as confirmed findings. Keep the output proportional to the requested scope. No findings is a valid outcome; do not manufacture findings. Distinguish functional bugs noticed incidentally from maintainability smells; this is not a security audit.

## 4. Apply changes only when asked — quality gate

1. Inspect worktree and preserve unrelated/user changes. Select only Confirmed findings with high plan confidence, concrete net benefit and authorized scope. Investigate unresolved candidates; defer if the prerequisite cannot be satisfied. Avoid implementation changes that require unauthorized public API, business-rule, invariant, migration or architecture changes. Do not pass unchecked booleans or policy results that allow callers to bypass existing invariants.
2. **Baseline gate.** Select checks by risk as above and identify the affected contracts and consumers. Establish any necessary comparison inputs and performance baseline before editing. Capture baseline with supported tests; add targeted characterization before refactoring when coverage is insufficient. Record pre-existing failures and their causal relationship (test names alone are not proof). Proceed with an imperfect baseline only when relevant behavior can be established and failures are demonstrably unrelated or isolated by sufficient alternative checks. If material equivalence cannot be verified, defer. Preserve success/error semantics, defaults, side-effect order, serialization, invariants, transaction/async cancellation, performance and public contracts as applicable.
3. Make the smallest coherent behavior-preserving change. Avoid needless interfaces, flags, generic utilities, unrelated formatting, or shifting invariants outside their rightful boundary. Treat missing validation or a changed business rule as a separate behavior-changing finding, not an implicit refactoring.
4. **Final gate.** Re-run the selected checks on the clean candidate, compare against baseline, investigate any relevant behavior or performance regression, inspect the final diff and repeat the original diagnostic/change scenario. Keep any mutant out of this comparison. Check for new smells (especially indirection, coupling and speculative abstractions). Mark Verified only if the relevant checks actually pass or known unchanged failures are demonstrably unrelated, the contract is preserved to the extent supported by the evidence, and the intended improvement is demonstrated. Full-suite success is not always necessary; targeted checks must cover the affected behavior and risk.
5. On a new failure, regression or insufficient post-change verification, isolate and correct it within scope, then rerun the gate. If unresolved, safely undo only your own isolated changes if possible without disturbing user work; otherwise leave the state explicitly Unverified/Failed, identify the exact edits and blockers, and do not claim completion or publish them. Do not weaken tests to obtain a pass.
6. Report applied findings, changed files, baseline/final checks with actual outcomes, before/after benefit, execution status, deferred findings and residual risks. Do not publish unless explicitly asked.

The taxonomy follows [Refactoring Guru's Code Smells catalog](https://refactoring.guru/refactoring/smells). The references contain original illustrative Python examples and review-specific confirmation criteria; adapt semantics to the target language and framework. Treat examples as exercises in reasoning, not templates to apply mechanically.

For skill maintenance only, [regression-cases.md](references/regression-cases.md) defines repeatable evaluation scenarios and expected decisions. Do not load its answer key during ordinary reviews or leak it into independent test prompts.
