# Checking a refactoring recommendation

Choose checks that could change the decision. State the risk, relevant contract, expected observation and a counterexample before running a probe. Use project tooling and small deterministic fixtures. For a docstring correction, inspecting the documented behavior and running a focused example can suffice.

## Scope and isolation

- Default to read-only review. Inspect code, existing tests and available reports. Run safe non-writing checks only when appropriate. If the user only requests a review, describe any proposed mutation or patch without applying it.
- When the user requests experimental validation or implementation, isolate intentional faults from the worktree and the proposed fix. Use separate disposable copies or equivalent in-memory isolation. Keep user changes in the baseline. Avoid external services, persistent stores, secrets and network side effects. If isolation is unavailable, skip fault injection and explain any consequential uncertainty.
- Label baseline, candidate and optional mutant clearly. Check which source is loaded, including imports and caches. Run identical commands, fixtures and environment settings. Verify the baseline first. A harness failure, unexpected import path or pre-existing failure cannot establish a regression or test gap. Never deliver an intentionally faulty change.

## Differential testing

Use when two paths should agree or a refactor could alter behavior across inputs. Compare original and candidate on identical inputs. For two entry points, compare only contractual invariants and account for legitimate differences such as extra path prefixes. Include boundary values, failures and representative variants. Fix random seeds or control clocks where relevant.

Capture the externally observable results that matter, such as exception type and fields, error paths, ordering, side effects, termination and cancellation. Avoid masking meaningful differences through normalization. Report cases compared, mismatches and one minimal reproducer for any divergence. A difference needs triage against the contract. Agreement only covers the tested inputs and may preserve a pre-existing bug.

## Targeted mutation testing and test gaps

Use when duplicated knowledge could drift, the cost of a missed edit matters, and the current tests' sensitivity is uncertain. Start with one plausible single-site change that should affect an observable invariant. Run the same relevant existing tests against the baseline and mutant. Confirm that the mutated branch ran and independently show a behavior difference with a focused example.

- A baseline-green test failing for the intended reason detects that fault. Record the test and observed difference.
- If the selected suite passes despite a demonstrated contract violation, report a test gap **in that suite**. Name the surviving change, input, expected vs actual output and the missing assertion. Verify a focused regression check passes on the original and fails on the mutant when possible. Check it on the candidate as well.
- If no behavioral difference is established, classify the result as inconclusive. Consider an equivalent mutation, missed branch, wrong import or incomplete oracle. An unexplored branch from inspection alone is a potential gap. A surviving mutant does not prove a production bug or justify merging unrelated policies.

For example, if two paths omit a conditional keyword from error locations, stop omitting it in just one disposable path. Inspect the nested error location as well as the validity flag. A boolean-only comparison could miss a changed error path.

## Performance regression

When the changed operation is on a measured or credible hot path, or a performance contract applies, prefer the existing benchmark. Exercise the modified path and an unaffected control, with representative workload sizes, comparable warm-up, repeated interleaved runs and the same environment. Consume lazy results. Report units, workload, repetitions, typical value and variability for both versions. Compare against agreed budgets when available. Do not invent a threshold, infer speed from code size, or use one noisy timing as a verdict.

If variation obscures the effect, state that it is inconclusive. If performance is material to approval and remains uncertain, investigate or defer. Unmeasured speed alone does not block unrelated safe edits.

## What to report

For each material claim, distinguish code inspection, an independently reproduced observation, a supplied report and a proposed check. Tie results to the tested revision, cases and limitations. A verified test gap, demonstrated behavior equivalence on selected inputs and a measured performance effect are different claims. Report any remaining risk separately from the value of the proposed design.
