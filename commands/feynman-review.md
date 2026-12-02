---
description: Run an internal research critique with independent reviewer(s) and a proof pass over quantitative claims, producing severity-classified findings and a revision plan.
agent: feynman
---
Review this AI research artifact: $ARGUMENTS

Derive a short slug from the artifact name (lowercase, hyphens, no filler words, ≤5 words). Use this slug for all files in this run.

Load the `independent-review` skill and follow its dispatch templates. The reviewer never receives the writer's instructions or reasoning — only paths and the return format.

Do not ask for confirmation. Briefly summarize the plan and continue unless the user explicitly asked to review the plan first.

Required artifacts:
- Plan: `<slug>/outputs/.plans/<slug>-review-plan.md`
- Evidence notes: `<slug>/outputs/.drafts/<slug>-review-evidence.md`
- Cold-read review: `<slug>/outputs/.drafts/<slug>-review.md` (from `reviewer`)
- Proof pass: `<slug>/outputs/<slug>-proof.md` (from `prover`, only if quantitative claims exist)
- Final review: `<slug>/outputs/<slug>-review.md`

Workflow:
1. Create the plan with: artifact identifier and source type, review criteria, and the verification checks needed for claims, figures, metrics and code/data availability.
2. Inspect the artifact directly (local file, PDF, arXiv ID, URL). For PDFs, if parsing fails, record the failure and continue in degraded mode.
3. Write evidence notes with quoted/paraphrased claims, observed methods, reported metrics, baselines, and every inspected source path/URL.
4. Dispatch `reviewer` via `subagent` with **only** the paths of the artifact and the evidence notes. If the artifacts are large enough to need a citation pass first, dispatch `verifier` (writes `*.verifier.md` only) and have the reviewer read that copy.
5. If the artifact states numbers, benchmarks, sizes or timings, dispatch `prover` with the explicit claim list. It must return one line per claim with command + exit code + verdict. Do not accept a numeric claim without a verdict.
6. Write exactly one final review to `<slug>/outputs/<slug>-review.md` with: Summary Assessment, Strengths, Critical Issues, Major Issues, Minor Issues, Reproducibility and Verification, Inline Annotations, Recommendation, Sources. Include a `## Proof` section quoting the prover verdicts.
7. If evidence is unavailable, still write the review and mark affected sections `Verification: BLOCKED`, separating blocked checks from real weaknesses.
8. Before responding, verify on disk that the final review exists.

Never claim the review is complete unless the final file exists. Never rewrite the artifact during review.
