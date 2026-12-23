"""Narration for the Harness² video, the single source of truth.

Each scene is a list of beats. Each beat is one spoken chunk; the scene code
plays the animations for that beat while it is being spoken.
See script.md for the visual plan and sources.
"""

NARRATION = {
    # ── 1. Hook ─────────────────────────────────────────────────────────
    "S1_Hook": [
        "Take one AI model, and give it a batch of office tasks. "
        "In Google's reported results, it scores seventy four percent. "
        "Then it scores eighty three. Same model, same weights, nothing retrained.",
        "What changed is the system around the model: its instructions, its tools, its memory. "
        "People call that system the harness.",
        "So here's the question. Can a harness be improved automatically, "
        "on a task it has never seen, with no answer key?",
        "Researchers at Google Cloud AI Research and Northwestern say yes. "
        "They call their method Harness Squared. Let's build it up, one piece at a time.",
    ],
    # ── 2. What a harness is ────────────────────────────────────────────
    "S2_Harness": [
        "Start with the model: a big block of frozen weights. "
        "By itself it only turns text into more text. To act as an agent, it needs a system around it.",
        "Harness Squared can edit eight parts of that system. Four are always on: "
        "the system prompt, guardrails, long-term memory, and tool guidance.",
        "The model reads these on every run, so every word you add is paid for again and again.",
        "Three more are used only on demand: skills, subagents, and scripts. "
        "They cost very little until something calls them.",
        "The last one, a plugin, sits inside the tool loop itself. "
        "A model can stop paying attention to a sentence in its prompt. It can't skip a plugin.",
    ],
    # ── 3. Naive approach and why it fails ──────────────────────────────
    "S3_Naive": [
        "Here's a task. Join two HR files. One lists the roles people have left. "
        "The other lists the positions that are open.",
        "The agent matches rows by exact name. But one file says HR, and the other says HR Manager. "
        "That row silently disappears, and the agent reports that it's done.",
        "The obvious fix is to ask the model to reflect, and write itself some advice. "
        "Double check your work. Be thorough. Be careful with names.",
        "Do that after every task and the prompt swells. And notice what's missing: "
        "we never checked whether any of that advice changes what the agent does.",
        "A score would tell us. But on a brand new task, there's no answer key. "
        "Take a moment. What else could you use?",
    ],
    # ── 4. Propose, Probe, Compose ──────────────────────────────────────
    "S4_ProposeProbeCompose": [
        "Here's the move. You can't grade the agent, but you can run it. "
        "So change the harness, run the same task again, and watch what behaves differently.",
        "Step one: propose. In the paper, a separate model, Claude Opus 4.8, acts as editor. "
        "It reads the full trace twice. The first pass only asks how the agent works, "
        "and suggests a script that lists every unmatched row.",
        "The second only asks what a practitioner would know. "
        "It suggests a rule: reconcile role names before you join.",
        "Step two: probe. Each edited harness runs the same task from scratch. "
        "Now there are three behaviors to set side by side.",
        "The original run drops the HR row without a word. The script run prints it as a leftover. "
        "The rule run maps HR to HR Manager, and keeps it.",
        "Step three: compose. Another pass merges only the edits that these traces support. "
        "Keeping the original harness is a perfectly valid answer too.",
    ],
    # ── 4b. A real case from the paper ──────────────────────────────────
    "S4b_RealCase": [
        "Here's a real case from the paper. The task: combine schedule, roster and budget files "
        "into a set of production documents. On the first try, the agent scored forty three. "
        "It never cross checked the files, and never reopened what it wrote.",
        "The first pass added a standing rule and a script that reopens every output. "
        "The second added a skill for reconciling those files, and a few notes on the tools.",
        "The composer kept all four, and the rerun scored seventy eight. "
        "It's one chosen example, but you can see the mechanism.",
    ],
    # ── 5. Objection: judging without an answer key ─────────────────────
    "S5_NoAnswerKey": [
        "You might object: without an answer key, how does it know which run was better?",
        "Strictly, it doesn't. There is no score. It compares what each run did and produced "
        "with what the task asked for. And every edit it keeps has to point to a moment in a trace.",
        "That's evidence, not proof. Each candidate ran only once, and the judge is a language model "
        "with its own blind spots. Even the released prompt says it: "
        "agreement is support, not independent proof.",
    ],
    # ── 6. Spending more: parallel and sequential ───────────────────────
    "S6_Budget": [
        "That was one step. You can spend more. Go wide: propose k edits of each kind, "
        "and compose k separate finals from all of that evidence.",
        "Or go deep: run k rounds in a row, each one editing the result of the last.",
        "Either way, a budget of k means four times k runs of the task. With more than one final, "
        "a blind selector reads the outputs, without knowing how each was made, and picks one.",
        "With Gemini on the coding tasks, raising k from one to five in parallel mode "
        "added four point three points.",
    ],
    # ── 7. The square: harnessing the harnessing ────────────────────────
    "S7_Squared": [
        "So far, whatever we learn vanishes when the task ends. "
        "The next task starts from zero and has to rediscover it.",
        "This is where the square comes in. After each task, a reflector reviews every edit that was tried, "
        "and marks it: helped, hurt, no observed effect, or confounded.",
        "Confounded means several things changed at once, so we can't tell which one mattered. "
        "The reflector is told to prefer that answer over inventing a cause.",
        "It writes at most one lesson, and files it, with the adopted harness, "
        "in a library for that kind of work.",
        "The next task still starts from the plain base harness. But now the editors can read the library, "
        "borrow parts, and check them again against new evidence.",
        "So one loop improves the agent, and a second loop improves how that improving gets done. "
        "Harnessing, squared. And the model's weights never move.",
    ],
    # ── 8. Results ──────────────────────────────────────────────────────
    "S8_Results": [
        "Does it work? They tested Gemini 3.5 Flash and GLM 5, each inside two coding agents. "
        "A single step gained up to eleven and a half points on office, web and code work, "
        "four and a half on JobBench, and nearly twelve on legal work. "
        "Those are the best cases.",
        "Here is Gemini on that first benchmark with a bigger budget, k equals five. "
        "Code, web and office all climb by seven to nine points, "
        "and finish above Meta Harness, which tunes a harness ahead of time on training tasks. "
        "It doesn't win everywhere: in one legal setup, Meta Harness stays ahead.",
        "Are all the pieces needed? They removed one at a time: the library, "
        "the two specialised editing passes, and the composing step. Each removal lowered the score.",
    ],
    # ── 9. What to keep in mind ─────────────────────────────────────────
    "S9_Caveats": [
        "Now, what's easy to miss? First, cost. Even the smallest budget runs the task four times, "
        "before counting the editing and composing.",
        "Second, the editor. In the main results it's a stronger model than the one doing the task. "
        "When they used one model for both jobs, at a budget of two, all five models tested still improved.",
        "Third, the starting point is a stock agent with almost nothing added. "
        "Against the best of four unchanged commercial and open agents, "
        "the lead shrinks to about five or six points.",
        "And fourth, it can backfire. The paper shows nine tasks that ended up worse. "
        "In one, the selector picked an answer scoring fifty five over one scoring ninety five.",
    ],
    # ── 10. Payoff ──────────────────────────────────────────────────────
    "S10_Payoff": [
        "So, back to our question. Can a harness be improved on a task it has never seen, "
        "with no answer key?",
        "Harness Squared's answer: don't guess what will help. Try it, compare what changes, "
        "keep what the evidence supports, and write down what you learned.",
        "The model doing the work never changes. Everything around it learns.",
    ],
}

SCENE_ORDER = list(NARRATION.keys())
