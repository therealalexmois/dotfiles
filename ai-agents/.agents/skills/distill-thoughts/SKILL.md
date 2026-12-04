---
name: distill-thoughts
description: Extract and formulate the user's own ideas from long, rambling speech, voice transcripts, or raw notes. Use for requests such as «вычлени мысль», «сформулируй, что я пытаюсь сказать» or «собери мои мысли». Preserve material qualifications and uncertainty. Use authoring when the user asks for a deliverable such as a message, article, or RFC.
metadata:
  version: "1.1"
  origin: first-party
---

# Distill Thoughts

Identify what the user is trying to say and express it in their own voice. Work
from the user's speech or notes, including corrections they make while thinking aloud.

## Workflow

1. Find the main idea, its supporting claims, and any separate ideas in the source. Keep a material qualification beside the claim it changes.
2. Check for contradictions or ambiguities that permit materially different interpretations. If one prevents a faithful formulation, ask one focused question. Preserve non-critical uncertainty in the result.
3. Formulate the ideas:
   - remove filler words, false starts, self-corrections, repetitions, and irrelevant digressions;
   - merge repeated fragments without dropping unique details;
   - reorder fragments when needed for coherence, without inventing causal or logical connections;
   - separate independent thoughts into distinct semantic blocks;
   - preserve the source language, tone, point of view, and degree of formality;
   - retain material examples, constraints, reservations, and confidence levels;
   - correct only unambiguous transcription, spelling, and grammar errors;
   - keep the amount of context needed to understand each thought.
4. Verify that each formulation is traceable to the source and that each material idea remains represented.

## Guardrails

- Do not add facts, arguments, conclusions, intentions, or context.
- Do not strengthen, soften, or resolve the author's position.
- Do not infer missing reasoning or silently choose among materially different interpretations.
- Keep the result as the user's formulation. If the user also asks for a text addressed to specific readers, first identify the ideas, then apply `authoring` to the requested document or message.
- Do not explain the editing process or list removed content.
- Do not optimize for a fixed reduction ratio; optimize for clarity and semantic fidelity.

## Output

Return only the distilled text, with no preface, commentary, change log, or analysis. Use headings or lists only when they are natural to the content. If a critical clarification is required, return only the focused question instead.
