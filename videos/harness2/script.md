# Harness²: improving the system around a frozen model

**Target:** about 6 minutes. **Audience:** has used an AI agent or chatbot; no knowledge of agent internals.
**Spoken text:** [`narration.py`](narration.py) is the source of truth. This file is the *visual plan* and the source list.

## Sources

The paper is [arXiv:2610.14224](https://arxiv.org/abs/2610.14224), *Harness²: Recursive Agent Harnessing for an Open World* (Xu, Chen, CuiZhu, Dalvi Mishra, Ming, Yu, Han, Lee, Pfister).

**The paper itself has not been checked.** arXiv was blocked where this video was made. Every claim comes from Google's code release, [google-research/harness2](https://github.com/google-research/harness2) at commit `6868817`:

| Claim in the video | Where it comes from |
|---|---|
| Two levels of recursion, weights fixed, no ground-truth feedback | `README.md` |
| Eight components; which are always on or on demand | `README.md`, `harness2/core/prompts.py` (surface tables) |
| INV and DOM editors, their two questions | `prompts.py` (`_INV_TEMPLATE`, `_DOM_TEMPLATE`) |
| Probe each candidate once, then compose; KEEP_BASE allowed | `harness2/core/recursion.py`, `prompts.py` (`aggregate`) |
| "Agreement is support, not independent proof" | `prompts.py` (`aggregate`) |
| Parallel and sequential modes; 4k rollouts | `recursion.py` (module docstring), `docs/EXPERIMENTS.md` |
| Blind selector for more than one final | `harness2/core/selection.py`, `schedule.py` |
| Verdicts helped / hurt / no observed effect / confounded; one lesson | `prompts.py` (`experience`) |
| Per-domain library; later tasks read earlier entries | `harness2/core/library.py` |
| +11.5, +4.5, +11.8 single-step gains | `README.md` |
| WorkBuddy-Bench bars and the +4.3 from k = 1 to 5 | `assets/harness2-video.mp4` (first 8 seconds) |
| Empty starting harness for WorkBuddy with OpenCode | `harness2/benchmarks/workbuddy.py` (`base_harness`) |
| A rollout downloaded its own rubric | `docs/EXPERIMENTS.md` (Web access) |

Notes on the less direct claims:

- The HR example is **illustrative**. It grows out of the workspace-fact example in `prompts.py` (`GENERALIZE`). The traces, edits, notes and verdicts shown for it are invented, and labelled so on screen.
- The `k = 1` bar (76.5) is derived: 80.8 minus the +4.3 shown in the overview video.
- "Some of the gain may come from having any harness at all" is our inference from the empty starting files, not a claim by the authors.
- The downloaded rubric came from a validation run of the code release, on JobBench with Codex. It says nothing about whether the reported numbers were affected.

## The arc (see docs/teaching_principles.md §9)

| Beat | Scene | One idea |
|---|---|---|
| Hook | S1 | Same model, very different scores: the harness changed |
| Setup | S2 | Eight editable parts, and what each one costs |
| Naive and problem | S3 | Self-written advice grows the prompt and is never tested |
| Key insight | S4 | You can't grade a run, but you can change one thing and compare |
| Objection | S5 | Comparing behavior is evidence, not proof |
| Mechanics | S6 | Spending more: parallel, sequential, blind selection |
| The square | S7 | A second loop records what each edit did, per domain |
| Payoff | S8 | Results |
| Honesty | S9 | Cost, weak starting point, best cases, leaked answers |
| Return | S10 | Answer the opening question |

## Colour ledger (fixed for the whole video)

| Thing | Colour |
|---|---|
| Frozen model | blue (`S.BLUE`) |
| Execution harness | teal (`S.TEAL`) |
| "How the agent works" edit (INV) | purple (`S.PURPLE`) |
| "What a practitioner knows" edit (DOM) | pink (`S.PINK`) |
| Composed result and the key idea | yellow (`S.YELLOW`) |
| Experience library (second loop) | orange (`S.ORANGE`) |
| Failure and cost | red (`S.RED`) |
| Supported by evidence | green (`S.GREEN`) |
