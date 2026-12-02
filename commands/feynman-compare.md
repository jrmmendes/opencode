---
description: Compare multiple sources on a topic and produce a source-grounded matrix of agreements, disagreements, and confidence.
agent: feynman
---
Compare sources for: $ARGUMENTS

Derive a short slug from the comparison topic (lowercase, hyphens, no filler words, ≤5 words). Use this slug for all files in this run.

Requirements:
- Before starting, outline the comparison plan: which sources to compare, which dimensions to evaluate, expected output structure. Write the plan to `<slug>/outputs/.plans/<slug>.md`. Briefly summarize the plan to the user and continue immediately. Do not ask for confirmation or wait for a proceed response unless the user explicitly requested plan review.
- Use the `researcher` subagent to gather source material when the comparison set is broad, and the `verifier` subagent (writes `<matrix>.verifier.md`; the lead applies it) to verify sources and citations.
- Build a comparison matrix covering: source, key claim, evidence type, caveats, confidence.
- Use a Markdown table for quantitative metrics and Mermaid for method or architecture comparisons when the structure is source-supported.
- Distinguish agreement, disagreement, and uncertainty clearly.
- Save exactly one comparison to `<slug>/outputs/<slug>-comparison.md`.
- End with a `Sources` section containing direct URLs for every source used.
