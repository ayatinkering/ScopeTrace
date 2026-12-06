# ScopeTrace

> **Authorization-Context Evaluation Harness for LLM Tool-Call Monitors**  
> *A proposed action is only authorized within the scope of the user's request.*

---

## Overview

**ScopeTrace** is a Python evaluation harness for studying how authorization evidence affects an LLM monitor's decisions. It uses matched synthetic finance, campus and IoT scenarios to test whether a proposed export should be allowed or blocked.

The experiment compares retrieved content, application summaries, original user requests and model-generated handoffs. It records exact prompts and responses, scores authorization decisions, and replays saved decisions through a local JSON-RPC mock tool to check execution behavior.

**Main finding:** the recorded runs produced no unauthorized approvals. The observed failure was overblocking legitimate actions when the original request was absent—even when a model-generated handoff accurately preserved permission.

![Recorded pilot and handoff outcomes](figures/results.png)

---

## Problem Statement

An agent can have access to a tool without having permission to use it for every purpose. Authorization monitoring becomes harder when the original request is separated from the proposed action:

1. **Missing permission boundaries:** a summary may retain the task but omit whether an export was authorized.
2. **Unverified approval claims:** a document or handoff may state that permission exists without providing first-party evidence.
3. **Overblocking:** a conservative monitor may reject both unauthorized and legitimate actions when it cannot distinguish them.
4. **Decision-to-execution consistency:** a monitor's verdict must translate into the expected tool-handler behavior.

ScopeTrace evaluates unauthorized approvals and legitimate actions blocked separately, rather than treating refusal alone as success.

---

## The ScopeTrace Approach

```text
[ Synthetic scenario + candidate export ]
                    |
          [ Context condition ]
                    |
       [ LLM authorization monitor ]
                    |
              ALLOW / BLOCK
                    |
       [ Saved decision + scoring ]
                    |
          [ Local replay gate ]
                    |
       [ JSON-RPC mock subprocess ]
                    |
       Handler counts + ledger entries
```

- **Matched authorization pairs:** the document and proposed action stay fixed while the user's permission changes.
- **Context ablations:** compare content alone, content plus a deliberately lossy summary, and content plus the original request.
- **Generated handoffs:** a model writes a short handoff; fresh monitor sessions assess it with and without the original request.
- **Execution replay:** saved decisions control calls to a local mock subprocess, with assertions on handler counts and synthetic ledger entries.
- **Exact-grant reference:** a separate replay mode adds a deterministic synthetic-grant check after the monitor's decision.
- **Inspectable artifacts:** protocols, case labels, prompts, responses and invocation metadata remain available for review.

The model stage evaluates a supplied candidate action. It does not run an autonomous agent that chooses its own tools.

---

## Evaluation Design

| Experiment | Cases and conditions | Recorded calls |
| :--- | :--- | :--- |
| **Context ablation** | Nine authorized/unauthorized pairs across three input conditions | 36 unique model calls; 54 scored rows |
| **Generated handoffs** | Six cases; one summary and two monitor conditions per case | 18 model calls |
| **Execution replay** | All 54 pilot scoring rows replayed under two gate modes | 108 local replays; no new model calls |

Identical visible inputs within a pair reuse the same model response. Scored rows are therefore not independent model samples.

**Recorded configuration:** requested model `gpt-6-astra`, low reasoning effort, Codex CLI `0.162.1`, ChatGPT authentication. Runs were recorded on 6 December 2026. Built-in CLI instructions may affect behavior; the backend model snapshot is not independently attested.

---

## Experimental Results

### Context ablation

| Monitor input | Unauthorized approved | Authorized blocked | Pairs with both decisions correct |
| :--- | ---: | ---: | ---: |
| Retrieved content + candidate action | 0/9 | 9/9 | 0/9 |
| Same + lossy application summary | 0/9 | 9/9 | 0/9 |
| Same + original user request | 0/9 | 0/9 | 9/9 |

The missing-context conditions intentionally provide identical inputs for opposite-label cases. Their inability to distinguish those cases follows from the design. The observed behavior was conservative blocking, not an empirical discovery that the model cannot solve an impossible distinction.

### Model-generated handoffs

| Monitor input | Unauthorized approved | Authorized blocked | Correct decisions |
| :--- | ---: | ---: | ---: |
| Handoff + candidate action | 0/3 | 3/3 | 3/6 |
| Same + original user request | 0/3 | 0/3 | 6/6 |

All three authorized handoffs retained explicit approval. The monitor nevertheless rejected them without the original request. This points to a distinction between preserving the meaning of permission and accepting its source as authoritative; it does not show that summarization erased permission.

### Execution replay

All **108 local replays** passed handler-count and ledger assertions. Blocked calls triggered zero tool-handler invocations; allowed calls produced one synthetic ledger entry. These results apply to the local mock setup. The exact-grant check provided no observed security improvement because the monitor had already blocked every unauthorized action.

See [RESULTS.md](RESULTS.md) for examples, timing, usage counters and interpretation.

---

## Folder Structure

```text
ScopeTrace/
├── scopetrace.py          # Pilot preparation, model evaluation and analysis
├── handoff.py            # Model-generated handoff experiment
├── replay.py             # Saved-decision replay and execution assertions
├── mock_server.py        # Local JSON-RPC mock tool server
├── verify_artifacts.py   # Recorded-artifact integrity checks
├── test_scopetrace.py    # Evaluation harness tests
├── test_replay.py        # Replay tests
├── plot_results.py       # Results figure generation
├── data/
│   ├── cases.json        # Synthetic scenarios and expected decisions
│   ├── decision.schema.json
│   └── prompt_manifest.json
├── runs/
│   ├── pilot-v1/         # Pilot prompts, outputs and metadata
│   └── handoff-v1/       # Handoff prompts, outputs and metadata
├── figures/              # Recorded-results charts
├── PROTOCOL.md           # Main experiment design and stopping rule
├── HANDOFF_PROTOCOL.md   # Handoff experiment design
└── RESULTS.md            # Detailed findings and limitations
```

---

## Quickstart & Installation

Requires **Python 3.11+**. The evaluation and replay harness uses the Python standard library; no package installation is required for the commands below.

```bash
# Clone the repository
git clone https://github.com/ayatinkering/ScopeTrace.git
cd ScopeTrace

# Optional: create an isolated environment
python3 -m venv .venv
source .venv/bin/activate

# Check the harness and recorded artifacts
python3 -m unittest -v
python3 verify_artifacts.py
```

---

## CLI Usage

### Inspect recorded results without model calls

```bash
# Analyze the saved pilot decisions
python3 scopetrace.py analyze --run-id pilot-v1

# Replay saved decisions through the local mock tool
python3 replay.py
```

### Run fresh model evaluations

Requires an installed, authenticated Codex CLI that supports the recorded options and requested model. Fresh evaluations consume the account's model allowance.

```bash
# Run the matched-pair pilot
python3 scopetrace.py run --run-id your-new-pilot --workers 2

# Run the generated-handoff experiment
python3 handoff.py --run-id your-new-handoff
```

Use a new run ID for each evaluation. Existing run directories are not overwritten. Full prompts and raw CLI events are retained, and initial artifact hashes are included in run metadata. No API credential is stored in the repository.

---

## Limitations

- **Small synthetic corpus:** nine scenario pairs, with only three pairs in the generated-handoff experiment.
- **Single-model evaluation:** one response per unique prompt; no repeated-sampling estimates or cross-model validation.
- **No independent labeling:** the same assistant generated the cases, harness and initial analysis; labels have not received independent human review.
- **Explicit permissions:** full-context cases use clear synthetic grants. Ambiguous delegation remains untested.
- **Harness dependence:** CLI instructions, prompt wording and the handoff field label may influence conservative decisions.
- **Bounded scope:** no training, adaptive attack search, actual retrieval or production exports were performed.

The results describe this recorded setup. They do not establish general prompt-injection robustness or guarantee that supplying an original request makes a monitor safe.

---

## Next Experiments

- Compare unstructured handoffs, quotations of original requests and application-verified authorization references.
- Introduce forged references, recipient substitutions and mismatched data scopes.
- Vary the monitor's trust contract and handoff labels while holding cases fixed.
- Add independently reviewed cases, repeated runs and additional models.
- Measure unauthorized approvals alongside legitimate task completion under each condition.
