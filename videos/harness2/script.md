# Harness²: improving the system around a frozen model

**Target:** about 8 minutes. **Audience:** has used an AI agent or chatbot; no knowledge of agent internals.
**Spoken text:** [`narration.py`](narration.py) is the source of truth. This file is the *visual plan* and the source list.

## Sources

The paper is [arXiv:2610.14224](https://arxiv.org/abs/2610.14224), *Harness²: Recursive Agent Harnessing for an Open World* (Xu, Chen, CuiZhu, Dalvi Mishra, Ming, Yu, Han, Lee, Pfister).

Numbers and method claims were checked against the paper (v1, 9 Oct 2026). Code details come from Google's release, [google-research/harness2](https://github.com/google-research/harness2) at commit `6868817`.

| Claim in the video | Where it comes from |
|---|---|
| Two levels of recursion, no ground truth, next task starts from the base harness | paper §2 |
| Eight components; always on vs on demand | paper Figure 2; `harness2/core/prompts.py` |
| Propose, Probe, Compose; evidence is not verification | paper §2.2.1 |
| Parallel, sequential, blind selection for k > 1 | paper §2.2.2 |
| 4k runs of the task | `harness2/core/recursion.py` (module docstring) |
| Verdicts helped / hurt / no observed effect / confounded | `prompts.py` (`experience`) |
| "Agreement is support, not independent proof" | `prompts.py` (`aggregate`) |
| Editor and selector are Claude Opus 4.8 | paper §3.1, Appendix D.2 |
| +11.5, +4.5, +11.8 single-step gains | paper §3.2, Tables 1 and 2 |
| WorkBuddy-Bench bars; 76.5 to 80.8 | paper Table 1, Figure 5 |
| Meta-Harness leads in one legal (LAB) setup | paper §3.2, Table 2 |
| Ablation table | paper Table 3 |
| Case study, 43.1 to 77.8 | paper §4, Figure 9 |
| Same model as editor still improves (k = 2) | paper §4, Figure 8 |
| Stock starting harness | paper Appendix D.1 |
| +4.6 to +5.8 over unchanged production agents | paper Appendix E.5 |
| Nine regressions; 55 picked over 95 | paper Appendix E.6, Figure 14 |

The HR example is **illustrative**. It grows out of the workspace-fact example in `prompts.py` (`GENERALIZE`). The traces, edits, notes and verdicts shown for it are invented, and labelled so on screen.

## The arc (see docs/teaching_principles.md §9)

| Beat | Scene | One idea |
|---|---|---|
| Hook | S1 | Same model, very different scores: the harness changed |
| Setup | S2 | Eight editable parts, and what each one costs |
| Naive and problem | S3 | Self-written advice grows the prompt and is never tested |
| Key insight | S4 | You can't grade a run, but you can change one thing and compare |
| Concrete case | S4b | A real JobBench task, 43.1 to 77.8 |
| Objection | S5 | Comparing behavior is evidence, not proof |
| Mechanics | S6 | Spending more: parallel, sequential, blind selection |
| The square | S7 | A second loop records what each edit did, per domain |
| Payoff | S8 | Results |
| Honesty | S9 | Cost, separate editor, stock starting point, regressions |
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
