# Geluk curriculum English-50 reference-voting pilot

**Evaluation completed:** 2026-12-14 23:58 UTC (2026-12-15 in India).  
**Dataset:** buddhistbench-geluk-en50, 2026-12-15.draft1 (Arena dataset version 1).  
**Status:** completed pilot; dataset release pending source-license clearance and specialist review.

This record documents the actual Arena evaluation [Tibetan Buddhist knowledge — AI voting with source references](https://buddhistai.org/leaderboards?evaluation=1f2fecb8-8447-5352-9017-0c720d05b706&method=ai). It is a Geluk scholastic knowledge pilot, not a general Tibetan Buddhist or pan-Buddhist score.

## Dataset

50 English open-ended questions, translated from Tibetan pedagogical question-and-answer material from the Ganden Shartse curriculum. Each has a source-authored human Tibetan reference answer translated into English with AI assistance. The English versions are not independently specialist-approved.

| Topic | Questions |
| --- | ---: |
| Abhidharma | 10 |
| Logic | 10 |
| Madhyamaka | 10 |
| Mahayana | 10 |
| Vinaya | 10 |

The exact frozen questions and reference answers remain in the Arena study. This manifest is not a substitute dataset. Under the repository's [exam permissions policy](../../docs/exams.md), public release of the source-derived items requires documented compatible licensing; no such grant has been verified. No private Drive identifiers, raw questions, answers, or credentials are included here. Do not treat the repository's MIT license as a license grant for the underlying material.

## Evaluation protocol

- 15 candidate model variants, 750 recorded outcomes on the 50 questions.
- 400 valid pairwise comparisons, zero failed comparisons in the final reference run.
- One independent judge: `openai/gpt-6-astra-pro`.
- Candidates receive the questions and shared task context, not the reference answers. The judge receives the same task context, candidate outputs and translated human reference.
- Matched blind evaluation reuses the same outputs and comparison pairs.
- This is a pairwise preference/Elo study, not the repository's standard absolute-score or multi-judge protocol. Keep results separate.
- English-only; translation review and specialist human validation remain outstanding.

## Frozen run identifiers

- Reference set SHA-256: `b1be2e1462b0b3b9d3212e944f9fc080db68decdda7def6596e8b7074268093c`
- Answer configuration SHA-256: `3e4119a5e83f3b0ae5c43ef62617c54c1c63f110bf662603e915a02937eaa211`
- Answer content SHA-256: `3130919c0e8da5a8d55d7a05e5df82b08b2e61191f15f28370ffed29c9ba472e`
- Rubric version SHA-256: `c7ddffe975369af8eb49c6ed0f4bbd9974d1340c965734a92be4322e997c7c04`
- Judging protocol: `buddhist-ai-pairwise-v2`
- Pairing protocol: `balanced-question-coverage-v1`

## Candidate pool (API identifiers)

- `openai/gpt-6-luna`
- `openai/gpt-6.2-sol`
- `google/gemini-4-hydrogen`
- `google/gemini-4-neon`
- `anthropic/claude-sonnet-5.5`
- `x-ai/grok-4.7`
- `deepseek/deepseek-v4.1-flash-1214`
- `bytedance-seed/seed-2-1-turbo`
- `qwen/qwen4-max`
- `tencent/hy4`
- `moonshotai/kimi-k3.1-pro`
- `baidu/ernie-5.5-flash-preview`
- `z-ai/glm-5.4`
- `minimax/minimax-m4`
- `stepfun/step-5`

## Release checklist

1. Record the source institution's permission and compatible license.
2. Export the exact frozen English questions and reference answers, retaining stable item identifiers and sanitized source provenance.
3. Review the translations and references with qualified specialists; preserve the original pilot version separately from any corrected version.
4. Mark the public split as exposed to possible future training contamination.
5. Register the track and release it according to the repository's review and versioning rules.
