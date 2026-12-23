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
        "So here's the question. Can an agent improve its own harness, "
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
        "Step one: propose. Two editors read the full trace of the first run. "
        "One only asks how the agent works. It suggests a script that lists every unmatched row.",
        "The other only asks what a practitioner would know. "
        "It suggests a rule: reconcile role names before you join.",
        "Step two: probe. Each edited harness runs the same task from scratch. "
        "Now there are three behaviors to set side by side.",
        "The original run drops the HR row without a word. The script run prints it as a leftover. "
        "The rule run maps HR to HR Manager, and keeps it.",
        "Step three: compose. Another pass merges only the edits that these traces support. "
        "Keeping the original harness is a perfectly valid answer too.",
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
        "On the coding tasks, raising k from one to five in parallel mode "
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
        "Does it work? They tested Gemini and GLM models on three professional benchmarks. "
        "A single step gained up to eleven and a half points on office, web and code work, "
        "four and a half on a benchmark called JobBench, and nearly twelve on legal work.",
        "Here is that first benchmark with a bigger budget, k equals five. "
        "Code, web and office all climb by seven to nine points, "
        "and finish above another harness optimizer, called Meta Harness.",
    ],
    # ── 9. What to keep in mind ─────────────────────────────────────────
    "S9_Caveats": [
        "Now, what's easy to miss? First, cost. Even the smallest budget runs the task four times, "
        "before counting the editing and composing.",
        "Second, the starting point. In the released setup for that office benchmark, "
        "the OpenCode agent begins with an empty system prompt and no memory. "
        "Some of the gain may come from having any harness at all.",
        "Third, the headline numbers say up to. They are the best cases across the setups tested.",
        "And fourth, these benchmarks are public. The release warns that in one test run, "
        "an agent downloaded its own grading rubric without being asked. "
        "Block those sites before you trust a score.",
    ],
    # ── 10. Payoff ──────────────────────────────────────────────────────
    "S10_Payoff": [
        "So, back to our question. Can an agent improve itself on a task it has never seen, "
        "with no answer key?",
        "Harness Squared's answer: don't guess what will help. Try it, compare what changes, "
        "keep what the evidence supports, and write down what you learned.",
        "The model stays exactly the same. Everything around it learns.",
    ],
}

SCENE_ORDER = list(NARRATION.keys())
