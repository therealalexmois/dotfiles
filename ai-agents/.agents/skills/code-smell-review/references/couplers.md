# Couplers
Evaluate semantic dependency and ownership, not number of imports, dots or wrappers alone.

## Feature Envy
- Criterion: Behavior is owned by the wrong component, causing avoidable knowledge of another component's domain semantics or representation. Repeated rules or private attribute access are not required.
- Signals: Many accesses to another object, little use of own state, external calculations from another aggregate's data, documented owner changes propagating outside. Check whether an intentional mapper, functional transformation, domain service or policy rightfully combines inputs.
- Smell: `InvoicePrinter` recomputes tax from `invoice.lines`, `invoice.tax_region`, `invoice.exemptions` instead of delegating to authoritative invoice pricing behavior.
- Counterexample: a mapper, report renderer, orchestrator, strategy or domain service intentionally combines data from other objects; moving presentation into entities would invert dependencies.
- Refactor: move cohesive calculation to rightful domain owner or shared policy, not necessarily the object with most attribute accesses. Verify outcomes and dependency direction.

## Inappropriate Intimacy
- Criterion: An implementation depends on another component's hidden representation or bypasses its invariant boundary, causing unnecessary change coupling or fragility.
- Signals: Cross-owner private state mutation, cyclic knowledge, leaked internal object graphs, representation changes requiring external fixes. Check intended sharing, public contracts, cohesive internal helpers and actual invariant ownership.
- Smell: `shipping.mark_sent()` writes `order._state` and `order._events.append(...)`, bypassing transitions.
- Counterexample: deliberate internal helpers inside a single tightly cohesive module, shared immutable contracts, or an approved aggregate boundary with internal coordination.
- Refactor: expose intent-based operation (e.g., order.mark_shipped), reduce bidirectional/private knowledge. Verify invariant, events, side effects and dependency direction.

## Incomplete Library Class
- Criterion: A missing library capability actually needed by consumers causes concrete avoidable workaround cost or inconsistent behavior; repetition is corroborating but not required.
- Signals: Repeated pagination, awkward lifecycle/error handling, complex single workaround; inspect installed version, supported extension points and existing helpers. A missing convenience with trivial local use is not enough.
- Smell: each client of an SDK manually maps the same pagination tokens and termination conditions because it has no iterator.
- Counterexample: one local use of a missing convenience, stable direct calls, or a documented upstream solution already available; do not wrap an entire library for a hypothetical issue.
- Refactor: add a focused helper, adapter or supported local extension (avoid monkey patching by default). Verify version contract, edge cases, cleanup and error propagation.

## Message Chains
- Criterion: A caller is unnecessarily coupled to the intermediate structure of objects whose representation it should not know, with plausible concrete change cost.
- Signals: Traversal across ownership boundaries, branching on intermediate internals, repeated knowledge of the graph, changes to intermediates breaking callers. Check published projection/schema, fluent builder, pipeline or stable intentionally exposed structure and actual compatibility obligations.
- Smell: `order.customer.account.profile.billing_address.country` repeated outside the relevant owner for pricing decisions.
- Counterexample: cohesive fluent APIs, query builders, immutable projection traversal or collection pipelines; repeated dots alone do not imply excessive coupling.
- Refactor: expose a meaningful query or return a purpose-built read projection where justified. Do not add forwarding methods for every attribute. Verify null/missing-data cases and avoid a Middle Man.

## Middle Man
- Criterion: Even a single forwarding layer may add concrete navigation or coupling cost without semantics, a useful contract or boundary protection.
- Signals: Pure delegation, redundant interfaces, exposed underlying concepts, no policy or dependency isolation. Confirm actual architectural direction, public API, testing, adapter duties and cross-cutting behavior rather than counting forwarding methods.
- Smell: `class UserService: def by_id(self, id): return self.repo.by_id(id)`, repeated for every repository method, used only as an otherwise purposeless pass-through.
- Counterexample: ports/adapters, meaningful facades, ACLs, tracing/auth/cache/retry boundaries, transaction management, dependency inversion, or composition with a genuine public contract—even if currently thin.
- Refactor: remove or collapse pointless forwarding only when callers can safely depend on the target; preserve boundary responsibilities and dependency direction. Verify public interfaces, instrumentation and error mapping.
