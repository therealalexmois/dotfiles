# Change Preventers
Judge the topology of changes, not the number of methods or files. A single cohesive entity can contain diverse operations. A well-layered feature often legitimately touches several files.

## Divergent Change — multiple independent reasons for change converge on one owner
- Criterion: At least two distinct grounded change drivers converge on one owner, and that convergence causes avoidable comprehension, modification or verification cost. Merely having multiple operations or business rules does not prove the smell.
- Signals: Independent stakeholders/policies, unrelated method clusters, collaborators, tests or cadence; repeated independent modifications, or static code/contract demonstrating separation. Shared invariants or joint releases do not by themselves prove cohesion; analyze whether independent policy decisions can change without weakening the invariant. History is corroboration, not prerequisite; drivers must be grounded in code, requirements or observed changes.
- Smell:
  ```python
  class Order:
      def accept(self):
          if self.city == "N" and not registry.is_eligible(self.customer):
              raise IneligibleCustomer()
          self.status = "accepted"

      def cancel(self):
          if self.city == "N" and not registry.is_eligible(self.customer):
              raise IneligibleCustomer()
          self.status = "cancelled"

      def total(self):
          return self.subtotal * (0.9 if self.city == "M" else 1)
  ```
  This is not automatically a finding. Investigate whether eligibility changes independently from pricing (e.g., compliance registry revisions vs marketing campaigns), whether eligibility logic is duplicated, and whether these responsibilities have separate inputs/tests. If so, independent changes converge on Order and changing compliance risks pricing/lifecycle code. Extract eligibility and pricing decisions only where independence is supported; keep transition invariants with Order. Keep authorization/invariant enforcement at the correct boundary; use pure policy functions or typed policy values only when their provenance and validity cannot be bypassed by a caller. Avoid infrastructure dependencies in a pure domain entity.
- Counterexample:
  ```python
  class Order:
      def accept(self):
          if self.status != "pending":
              raise InvalidTransition()
          self.status = "accepted"

      def cancel(self):
          if self.status not in {"pending", "accepted"}:
              raise InvalidTransition()
          self.status = "cancelled"
  ```
  These methods differ but govern the same lifecycle and shared invariant. Even city-dependent transitions may belong here when geography is part of that same cohesive invariant and rules evolve together. Do not split accept/cancel into separate services just because they are different operations. Do not replace every conditional with a strategy.
- Refactor: separate only the independently evolving decisions/responsibilities, or extract coherent methods if that suffices. For the city example, compare keeping Order with extracting a pure eligibility policy and pricing rule; preserve ownership of status mutation and pricing invariants. Verify city N acceptance/cancellation eligibility, city M pricing, default cities, invalid transitions, and behavior of existing callers.
- Acceptance: a representative eligibility change can be localized without touching pricing/transition internals; representative pricing change does not modify eligibility; aggregate invariant remains enforced. If no independent change driver can be shown, keep or investigate.

## Shotgun Surgery — one rule change fans out across multiple owners
- Criterion: One grounded semantic change demands avoidable coordinated production edits across distinct definitions or components because knowledge is distributed or boundaries leak. Repeated identical code is not required.
- Signals: Duplicated decisions, leaked representation, scattered dispatch, mechanically propagated signatures/constants with no independent purpose; missed edit causes a concrete inconsistency. Count semantic sites, not files, and distinguish necessary interface, storage, deployment, versioning and test changes.
- Smell:
  ```python
  # checkout.py
  def checkout_fee(total):
      return 0 if total >= 100 else 5
  # estimate.py
  def estimate_fee(total):
      return 0 if total >= 100 else 5
  # invoice.py
  def invoice_fee(total):
      return 0 if total >= 100 else 5
  ```
  A change to the same free-shipping threshold requires three production edits. A forgotten edit makes estimates and invoices disagree. Validate that all three genuinely represent the same rule; identical values are not enough.
- Counterexample: adding a new endpoint requires route, use case, adapter, schema, tests and possibly migration; each is a distinct responsibility, not necessarily duplicated knowledge. Likewise separate quote and settlement fees may intentionally diverge.
- Refactor: choose the correct rule owner, consolidate knowledge into a small named function/value/policy; redirect consumers without coupling unrelated modules. Verify boundary values, all production consumers and contract compatibility.
- Acceptance: one threshold or rule change needs one authoritative definition plus appropriate tests. Do not hide unavoidable interface/migration changes by building a god object.

## Parallel Inheritance Hierarchies
- Criterion: Introducing or changing a subtype in one hierarchy forces redundant corresponding structure in another hierarchy, with concrete ongoing coupling cost.
- Signals: Mirrored subtype pairs, repeated dispatch/mappings, synchronized extension steps, no independent capability. Check whether the other hierarchy implements genuinely distinct behavior/contracts; predictable pairing alone is not proof.
- Smell: every `CardPayment`, `WirePayment`, etc. requires `CardPaymentFormatter`, `WirePaymentFormatter` subclasses containing only the corresponding metadata and repeated dispatch.
- Counterexample: independent domain and adapter families with genuinely different evolution, or separate plugins implementing different capabilities where not every subtype has a partner.
- Refactor: move trivial data/behavior to its owner, use composition or a localized mapping/registry; retain real boundaries. Verify all pairings, extension contracts and unsupported combinations.
- Acceptance: add/change a supported subtype without obligatory redundant hierarchy changes, unless the separate capability legitimately needs implementation.

## Investigation method
- Read changed symbols and call sites; inspect blame/log/diffs for relevant behavior if available (e.g. git log --follow -- path/to/file, git log -p -- relevant paths). Avoid treating merge commits, renames, formatting or bulk migrations as proof of coupling.
- For every Change Preventer candidate, form a compact change matrix: scenario | driver and source | current necessary production edit sites | current accidental production edit sites | consequence if missed / comprehension or retest cost | expected necessary/accidental sites after refactor | verification. Mark observed changes versus grounded thought experiments. If the sites do not yet resolve, mark unknown and investigate; do not fabricate a prior change. A change driver may need to alter one necessary rule but still cause excess navigation/retesting because independent concerns are tangled.
- A shared release cadence, shared invariant, number of files or co-change count alone does not decide the diagnosis. Analyze coupling of decisions, not time coincidence. Do not centralize unavoidable distinct contracts and do not equate a local cohesive invariant with a reason for extraction. For an MR, attribute the smell against the actual base; pre-existing debt may still matter when the proposed change aggravates a concrete risk.
- Many drivers → one owner suggests Divergent Change. One driver → many owners suggests Shotgun Surgery. One subtype → another subtype suggests Parallel Inheritance Hierarchies. They can coexist; diagnose the underlying cause instead of double-counting.
