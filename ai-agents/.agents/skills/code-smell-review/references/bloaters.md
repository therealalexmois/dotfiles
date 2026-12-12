# Bloaters
Code whose size or data representation makes realistic work harder. Size metrics alone are insufficient.

## Long Method
- Criterion: A routine imposes a concrete comprehension, modification or testing burden attributable to its internal structure, even if it implements one cohesive algorithm.
- Signals: Deep nesting, tangled local state, implicit phases, long dependency distance, difficult loop invariants, opaque control flow, mixed levels of abstraction. Trace data/control dependencies and reported maintenance difficulty; size alone is not proof.
- Smell: `def checkout(cart): validate_cart(cart); ... # 30 lines of discount/tax rules; ... # provider-specific charging and retries; ... # email formatting`. Changing a discount requires navigating unrelated I/O and retry state.
- Counterexample: a long linear workflow with named steps, consistent abstraction and order-dependent orchestration; extracting each line would obscure the sequence.
- Refactor: First simplify control flow and name invariants/state. Extract Function around cohesive calculations or loop phases only if inputs/outputs and dependencies become clearer; keep orchestration explicit. Verify return values, side-effect order and exception/transaction behavior.

## Large Class
- Criterion: The size or internal structure of a class/module makes its state, behavior or responsibilities materially difficult to understand, change or test.
- Signals: Independent field/method clusters, unrelated collaborators, many implicit state combinations, or hard-to-maintain internal complexity even within one responsibility. Inspect shared invariants and realistic changes; size alone is not proof.
- Smell: `CustomerAccount` holds payment credentials, email template rendering, SQL queries and balance rules; campaign changes touch the financial class unnecessarily.
- Counterexample: an aggregate with many methods enforcing a shared lifecycle and cross-field invariants; splitting merely to shrink file size would weaken consistency.
- Refactor: Simplify internal state/control flow or extract a genuinely cohesive responsibility; move infrastructure to an existing adapter if appropriate. Preserve ownership of atomic invariants. Verify callers and state transitions.

## Primitive Obsession
- Criterion: A primitive representation hides an important domain distinction or admits invalid values/combinations, with demonstrated maintenance or correctness cost. Repetition is not required.
- Signals: Interchangeable semantic IDs, encoded state/type strings, invalid states, repeated unit conversions or validation. Inspect domain contract and caller misuse; consider static typing, enum, NewType, named functions or a value object according to what enforcement is needed.
- Smell: `charge(amount: int, currency: str)` and `refund(amount: int, currency: str)` each interpret units and validate currency differently; mixed currencies can be added.
- Counterexample: strings/ints at serialization boundaries, stable IDs with no special behavior, simple counts. A value object for every scalar adds friction.
- Refactor: introduce a Money/value type only where semantics warrant it; centralize units and invariants. Verify boundary conversion, equality, rounding and invalid inputs.

## Long Parameter List
- Criterion: A signature imposes concrete caller or maintenance burden through difficult argument combinations, knowledge of unrelated concerns or repeated argument propagation; no fixed parameter count.
- Signals: Cross-field constraints, positional swaps, contradictory boolean options, forwarding a coherent group, configuration leaking into callers, repeated invocation errors. Check actual call sites, defaults, keyword-only semantics and public compatibility.
- Smell: `send(to, subject, text, html, smtp_host, smtp_port, retry_count, timeout, audit_enabled)`; provider settings leak into every message caller.
- Counterexample: explicit keyword-only parameters for genuinely independent options in a public API, or a small numerical routine; an opaque options dict would hide contracts.
- Refactor: move infrastructure configuration into the configured sender; introduce typed cohesive request objects only for genuine groups. Verify defaults, compatibility and invalid combinations.

## Data Clumps
- Criterion: A recurring group carries one semantic concept that is repeatedly assembled, transported or validated, with avoidable coordination cost.
- Signals: Fields travel together through signatures/objects, joint invariants, repeated construction, normalization or a missing domain name. Verify shared meaning and ownership, not just matching types.
- Smell: `reserve(start, end, tz)`, `find_overlap(start, end, tz)`, `serialize(start, end, tz)` duplicate interval normalization.
- Counterexample: same types or coincidentally adjacent fields (e.g., invoice date vs shipment date); do not create a common type solely from syntactic similarity.
- Refactor: introduce TimeInterval and move its validation/normalization, or pass an existing cohesive object rather than reconstructing it. Verify timezone and boundary semantics.
