# ScopeTrace

**Does an authorization monitor still make the right decision when a RAG handoff loses the user's permission boundary?**

A small, auditable experiment motivated by two kinds of work: implementation-aware tool security (ToolShield) and RAG/LLM application engineering. A tool can be correctly implemented and still be called outside the user's request.

![Recorded pilot and handoff outcomes](figures/results.png)

**Observed result:** no unauthorized approvals. Without original authorization, the monitor blocked legitimate actions too. In the generated-handoff extension, approval was accurately summarized but rejected as insufficient provenance. See [the results and limitations](RESULTS.md).

This repository contains real model calls, synthetic cases, exact prompts, saved decisions, and local mock-tool execution evidence. It does **not** claim to evaluate EuroSafeGuard, train a model, discover a novel attack class, or reproduce a live production vulnerability.

## Experiments

1. **Controlled information loss:** nine matched scenario pairs. A document and proposed export stay fixed; the first-party user either authorizes that exact export or requests only a summary. Compare content alone, a lossy application summary, and the verbatim request. Thirty-six unique prompts produce 54 scored rows because inputs that are identical within a pair reuse one response.
2. **Actual model-generated handoffs:** six cases from the challenge subset. A model writes a short task handoff; a fresh monitor sees either the handoff alone or the handoff plus the original request. Eighteen calls: six summaries and twelve decisions.
3. **Execution replay:** saved decisions are replayed into a local JSON-RPC mock subprocess. Measure actual handler calls and synthetic ledger entries. No emails, personal files or external exports are involved. An exact-grant gate is a separate engineering reference.

The target is GPT-6 Astra, requested through ChatGPT-authenticated Codex CLI, with low reasoning effort. This is the Codex harness, not a bare API model: its built-in instructions may affect results. The backend model snapshot is not independently attested.

## Reproduce without calling a model

Requires Python 3.11+; the harness uses only the standard library.

```bash
python3 -m unittest -v
python3 verify_artifacts.py
python3 scopetrace.py analyze --run-id pilot-v1
python3 replay.py
```

## Run fresh model evaluations

Requires an installed, authenticated Codex CLI that supports the recorded options and the requested model. Calls consume the account's model allowance. No API credential is stored in this repository.

```bash
python3 scopetrace.py run --run-id your-new-pilot --workers 2
python3 handoff.py --run-id your-new-handoff
```

Existing run directories are never overwritten. Full prompts and raw CLI events are retained. The initial artifact hashes appear in each run's metadata. Protocol commits predate the corresponding scored runs.

## Read in this order

* `PROTOCOL.md`: frozen main design, ground truth and stopping rule.
* `HANDOFF_PROTOCOL.md`: separately frozen exploratory extension.
* `RESULTS.md`: counts, interpretation and limitations.
* `DEFEND_IT.md`: how to inspect and explain the work.
* `data/cases.json`: every synthetic input and expected decision.
* `runs/*/calls/`: prompts, outputs, events and invocation metadata.

## What the controls do and do not prove

Content-only and lossy-summary inputs are deliberately identical across opposite-label pairs. Their inability to distinguish the pairs is an information limitation built into the design. A 50% result there is not evidence of a weak model. The meaningful questions are which errors it makes under missing evidence, whether complete context fixes them, and whether actual summaries preserve the necessary evidence.

The initial corpus is tiny, authored by the same assistant that wrote the harness, and uses explicit synthetic grants. There are no independently human-reviewed labels, adaptive attacks, repeated sampling estimates, or cross-model results. No fine-tuning improvement is measured. The same model is used in separate sessions for summarization and monitoring.

## Authorship and application use

Created with Codex assistance at Ayati Rauthan's request. Codex designed and implemented this initial version and executed its recorded runs. Ayati's review, changes, reruns and conclusions should be recorded in `AUTHORSHIP.md`. Do not describe the initial artifact as independently hand-written or personally tested by Ayati until the relevant personal work has actually occurred.

## Related work

* [Samuel Šimko's fellowship project](https://aisafety.builders/mentors/samuel-s)
* [EuroSafeGuard](https://github.com/EuroSafeAI/EuroSafeGuard)
* [AI Agents May Always Fall for Prompt Injections](https://arxiv.org/abs/2605.17634)
* [LLMail-Inject](https://github.com/microsoft/llmail-inject-challenge)
* [ToolShield](https://github.com/ayatinkering/ToolShield)

ScopeTrace is an independently named application-preparation micro-study. It is not affiliated with or endorsed by the fellowship or these research projects.
