# Object-Orientation Abusers
Assess substitutability and actual change cost; Python functions, protocols and composition are valid alternatives to class hierarchies.

## Alternative Classes with Different Interfaces
- Criterion: Implementations intended to satisfy the same consumer capability impose avoidable consumer-side adaptation because their contracts differ superficially.
- Signals: Repeated wrappers/branches, equivalent functionality with differing names or shapes, duplicated conversions. Check whether behavioral guarantees actually match and whether a single intentional boundary adapter already contains the difference.
- Smell: `S3Store.put(key, data)` vs `LocalStore.save(data, path)`; every consumer branches to store the same bytes.
- Counterexample: operations with different contracts (sync vs async, durable vs best-effort persistence) or one deliberate boundary adapter for a third-party SDK.
- Refactor: align owned interfaces or adapt external implementations behind a small protocol. Verify error, durability and return semantics, not just method names.

## Refused Bequest
- Criterion: Inheritance imposes inappropriate parent state or behavior, leading to invalid substitutability or concrete subtype complexity (including unused inherited infrastructure).
- Signals: Required methods rejected, strengthened preconditions, inconsistent postconditions, unused inherited state, overriding most behavior. Check parent contract, actual use and documented optional capabilities; unused members alone are insufficient.
- Smell: `ReadOnlyStore(Store)` overrides required `write` and `delete` with NotImplementedError, yet callers are promised writable Store.
- Counterexample: an explicitly optional capability, framework hook with a documented no-op default, or subtype that simply adds no new behavior.
- Refactor: segregate capabilities (e.g. ReadableStore, WritableStore) or replace inheritance with composition. Verify substitutability using real callers and contractual tests.

## Switch Statements
- Criterion: Type/state dispatch creates concrete maintenance or comprehension burden through proliferating or unwieldy variant logic. Repeated switches are sufficient evidence only when they duplicate the same decision or force avoidable coordination; repetition is not required.
- Signals: A single large deeply nested branch, multiple dispatch sites, frequent variant changes, tangled variant-local state, repeated fallback behavior. Compare centralized exhaustive dispatch, simple tables/functions and polymorphism; no blanket ban on match/if.
- Smell: `if kind == "card": ... elif kind == "wire": ...` repeated in charge, refund and reconciliation; introducing a provider requires editing each.
- Counterexample: one exhaustive `match` at a boundary, stable enum conversion, simple error mapping, or explicit state machine where central transitions are clearer than polymorphism.
- Refactor: consolidate dispatch first; introduce strategy/registry/polymorphism only when variant behavior warrants it. Verify all variants, unknown cases and failure behavior.

## Temporary Field
- Criterion: An object/module stores operation-local state unnecessarily, making validity or use depend on hidden temporal conditions or confusing shared state.
- Signals: Fields mostly absent, prepare-before-use dependencies, stale data, reentrancy/concurrency hazards, unrelated phases sharing mutable state. Check lifecycle contract, explicitly modeled optional state and cache semantics.
- Smell: `Report.prepare()` sets `self._rows` and `self._summary`; `render()` silently assumes prepare was called; reuse renders stale results.
- Counterexample: explicit optional domain state with valid transitions (e.g., paid_at before payment), cache with documented invalidation, or lazy initialization with guarded access.
- Refactor: use locals, an immutable prepared result, or an explicit phase/state object when needed. Verify absent state, repeat calls and concurrency if shared.
