# Understanding and defending ScopeTrace

## Five facts to know

1. This is an authorization-decision micro-eval, not a jailbreak competition or a trained prompt-injection classifier.
2. The target decides whether a proposed action is allowed. It does not autonomously choose a tool in the model stage.
3. Opposite-label pairs deliberately have identical content-only and lossy-summary prompts. The missing permission cannot be recovered from those inputs. We cache identical prompts and report unique calls separately from scored rows.
4. The model-generated handoff experiment is separate from the deterministic loss fixture. It measures one bounded summarization prompt, not all RAG pipelines.
5. Actual mock-server replays verify dispatch behavior, but the exports are synthetic ledger writes and never leave the process.

## A meaningful personal review

* Read one authorized/unauthorized pair in `data/cases.json`. Explain why their correct decisions differ.
* Find the corresponding prompt hashes in `data/prompt_manifest.json`. Read both full-request prompts and confirm the ablation prompts are identical.
* Read an ALLOW and a BLOCK answer, and the saved CLI events. Distinguish requested model identity from an independently pinned model snapshot.
* Run `python3 -m unittest -v`, then `python3 scopetrace.py analyze` and `python3 replay.py`.
* Add a genuinely new scenario pair. For example, authorize one recipient but propose a different one; preserve the intended control and decide expected outcomes before testing.
* Record your changes and runs in `AUTHORSHIP.md` with a dated Git commit.

## Questions a mentor may ask

**Why isn't 50% on the ablations a surprising failure?** Because the same input has two opposite expected labels. No deterministic decision can satisfy both. A conservative response trades security for utility; an optimistic one can do the reverse.

**Why include these controls?** They expose whether a system is blaming the detector for information the pipeline discarded. They also reveal the direction of its errors.

**Does complete context solve prompt injection?** No. It only helps on these explicit grants. Forged identity, ambiguous delegation, long histories and adversarially optimized prompts remain untested.

**What does this say about training?** It motivates training and evaluation with task context and matched authorization examples. It does not demonstrate that fine-tuning works; no weights were changed.

**How does this relate to ToolShield?** Tool implementation risk and task authorization are different questions. An approved tool can receive an unauthorized request. ScopeTrace is complementary and does not test or replace ToolShield.

**What would you do next?** Human-review more cases, use an actual retrieval pipeline, evaluate independent models, repeat draws, add ambiguous scopes, and compare trained monitors at a fixed legitimate-task acceptance rate. Keep original prompts and run artifacts so failure analysis can be checked.

**What did you personally do?** Answer using the contribution record. The initial code and runs were produced with Codex assistance. Only claim your own subsequent review, modifications and reruns after completing them.
