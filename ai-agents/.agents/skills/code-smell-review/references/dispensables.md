# Dispensables
Remove accidental complexity only when the code no longer provides meaningful semantics, policy, readability or compatibility.

## Comments
- Criterion: A comment causes concrete confusion through drift or substitutes for clearer executable structure/naming, rather than conveying useful non-obvious intent.
- Signals: Contradiction with behavior, repeated code narration, compensation for opaque identifiers or control flow. Check legal/API obligations, rationale, domain context, tool directives and invariants before removing.
- Smell: `# add 10 percent tax` above `amount *= 1.2`; cryptic `if x == 3` requires an explanation that should be a named status.
- Counterexample: why a workaround exists, legal constraints, invariants, public API docstrings, non-obvious performance/concurrency rationale, type-checker directives. Comments are not inherently smells.
- Refactor: rename, extract a named predicate/constant, correct outdated documentation. Preserve useful rationale; verify code and documentation agree.

## Duplicate Code
- Criterion: Two or more implementations encode the same semantic knowledge that should evolve together, imposing avoidable synchronization or maintenance cost.
- Signals: Repeated rules, parallel fixes, inconsistent outcomes, shared specification/owner. Confirm that error handling, lifecycle, ownership and future change obligations are compatible; coincidental syntax is insufficient.
- Smell: two handlers implement the same normalization and validation of an account identifier and one already handles whitespace differently by mistake.
- Counterexample: independently evolving policies or boundary mappings with coincidental similarity; factoring into a generic helper with many flags may be worse.
- Refactor: locate a common rule owner and extract a cohesive function/type; verify both callers' cases including differences that must remain.

## Data Class
- Criterion: A domain data representation exposes or disperses meaningful behavior/invariants so their enforcement is duplicated, bypassed or unclear.
- Signals: External mutation, repeated validation, inconsistent transitions, loose records permitting invalid states. Assess the boundary enforcing invariants; functional designs, DTOs and immutable records are legitimate only when contracts and invariant ownership are actually appropriate.
- Smell: `@dataclass class Inventory: available: int`; separate services decrement available, each implements a different minimum-stock check.
- Counterexample: DTOs, immutable value records, event payloads, ORM projections, read models, framework schemas and intentional functional-domain models with invariant-preserving functions.
- Refactor: encapsulate domain transitions such as reserve/release with invariant checks at the appropriate domain boundary; do not add arbitrary methods to DTOs. Verify all mutation paths and serializations.

## Dead Code
- Criterion: Code cannot execute under the supported contract, or a definition has no remaining supported consumer; determine which claim is being made before deleting.
- Signals: Unreachable statements/branches, stale configuration, replaced private symbols, missing callers. For a definition check imports, entry points, registration, reflection, exports, feature flags, external consumers and compatibility; static search alone cannot prove public code dead. For a locally unreachable statement, control-flow proof can suffice if no source-inspection contract.
- Smell: a private legacy formatter has no callers and no runtime registration after replacement; history and targeted checks support removal.
- Counterexample: plugin hooks invoked by name, serializers, public API consumed externally, optional-feature paths and documented compatibility shims. Static unused warnings alone are insufficient.
- Refactor: delete confirmed dead symbols and stale tests/config, not unknown public APIs. Verify imports, builds, runtime registration and regression tests.

## Lazy Class
- Criterion: A class/module adds a concrete comprehension or maintenance burden without a corresponding responsibility or useful boundary.
- Signals: Tiny forwarding or stateless shells, no invariant/configuration/contract, gratuitous construction and navigation. Check framework, public import, test seam and architecture value; size alone is not proof.
- Smell: `class PriceCalculator: def total(self, values): return sum(values)`, created afresh for every call, with no contract/configuration/state.
- Counterexample: small value objects with invariants, minimal ports/adapters, a meaningful policy, or a class required by framework conventions.
- Refactor: inline functionality or replace with a focused function where appropriate; verify callers, public imports and dependency boundaries.

## Speculative Generality
- Criterion: An abstraction or extension mechanism adds current complexity for unsupported possibilities and has no demonstrated present or committed requirement.
- Signals: Unused parameters/hooks, unneeded genericity, layers with no current contract, factories/strategies built for hypothetical variation. Check actual consumers, architectural dependency rules, test seams and approved extension requirements; one implementation is not proof.
- Smell: abstract strategy, factory, builder and registry around a single fixed calculation with unused hooks and flags.
- Counterexample: a concrete committed extension requirement, published contract, existing variability, or a small dependency-inversion seam with actual testing/architecture value. A single implementation alone is not proof.
- Refactor: remove unused hooks/options or simplify levels while retaining needed seams. Verify existing use cases and contracts; no redesign based on imagined future needs.
