"""Narration for the shoreline-problem video, the single source of truth.

Each scene is a list of beats. Each beat is one spoken chunk; the scene code
plays the animations for that beat while it is being spoken.
See script.md for the visual plan and sources.
"""

NARRATION = {
    # ── 1. Hook ─────────────────────────────────────────────────────────
    "S1_Hook": [
        "This chip, an NVIDIA H100, can do almost two quadrillion arithmetic operations every second.",
        "Now ask it to write with a seventy billion parameter language model, for a single person. "
        "It can't go much faster than about forty eight tokens, or word pieces, per second.",
        "Why does a chip this fast write this slowly? A big part of the answer is the length of its edge. "
        "People call this the shoreline problem.",
    ],
    # ── 2. Every token reads the whole model ────────────────────────────
    "S2_ReadEverything": [
        "Here's the model: seventy billion numbers, called weights. At one byte each, "
        "that's seventy gigabytes. They don't live inside the arithmetic units. "
        "They live in memory, off to the side.",
        "To produce a single token, the model has to use every one of those weights. "
        "So all seventy gigabytes travel to the chip. Then they do it again for the next token.",
        "Let's time the two halves. Each weight costs about two operations, a multiply and an add. "
        "At peak speed, all that math takes less than a tenth of a millisecond.",
        "Moving the weights, at three point three five terabytes per second, takes about "
        "twenty one milliseconds. Roughly three hundred times longer. "
        "The math is standing around, waiting for numbers to arrive.",
        "So the speed limit has a simple form. The time per token is at least the size of the model, "
        "divided by the memory bandwidth.",
        "You might object: real servers handle many users at once. They do, and it helps a lot, "
        "because one pass over the weights can serve the whole batch. "
        "But each person still waits for that pass, and each one has their own conversation "
        "history to read too. Bandwidth still bites.",
    ],
    # ── 3. What HBM is ──────────────────────────────────────────────────
    "S3_HBM": [
        "So we want more bandwidth. That's just the number of data wires, "
        "times how fast each wire runs.",
        "High bandwidth memory, or HBM, goes after the number of wires. Take thin slices of memory, "
        "stack them, and connect them straight through with thousands of tiny vertical channels.",
        "Then set the stack right beside the processor, on a slab of silicon called an interposer, "
        "whose wiring is far finer than anything on a circuit board.",
        "One HBM4 stack has two thousand forty eight data wires. At eight gigabits per second each, "
        "that's two terabytes per second. More than the entire memory system of an RTX 5090.",
        "Notice something, though. However tall you build the stack, everything comes out the bottom "
        "and crosses into one edge of the processor. Going from eight slices to twelve "
        "buys more capacity, and no extra wires.",
    ],
    # ── 4. The shoreline ────────────────────────────────────────────────
    "S4_Shoreline": [
        "Now look from above. This is the processor, and its perimeter is the only coast "
        "where data can come ashore. Engineers call it the shoreline, or the beachfront.",
        "HBM has to sit directly against it. Those fine wires on the interposer have to stay very short, "
        "so a second row behind the first has no way in.",
        "And you can't just make the processor bigger. The machines that print chips expose at most "
        "twenty six by thirty three millimeters at a time. An HBM stack is about eleven millimeters wide.",
        "So a long side holds three stacks. Two long sides, six. The other two sides are needed "
        "for links to other chips, and to the rest of the server.",
        "And that's the H100: close to the size limit, with six sites for memory. "
        "On the common version, five are active.",
        "So the coast is full. How would you get more memory bandwidth now? Take a moment.",
    ],
    # ── 5. Area grows faster than edge ──────────────────────────────────
    "S5_AreaVsEdge": [
        "Here's the heart of the problem. Compute lives in the area of the chip. "
        "Memory bandwidth arrives through its edge.",
        "Take a square chip and double its side. The area, and with it the room for math, "
        "goes up four times. The edge only doubles.",
        "And each new generation packs more math into every square millimeter. "
        "The coastline gets no longer.",
        "One trick is to join two full size chips together. The area doubles. "
        "But the joined sides are no longer coast, so in this picture "
        "the shoreline grows by only forty four percent.",
        "NVIDIA's Blackwell is built from two such chips. Each long side is now about fifty two "
        "millimeters, room for four stacks. That's eight in all, not the twelve that two separate "
        "chips could hold, for about eight terabytes per second.",
        "We can write this in one line. Bandwidth is the length of the shoreline, times "
        "how much data each millimeter can carry. The length is nearly maxed out, "
        "so the race is on for the second number.",
    ],
    # ── 6. Escape one: more per millimeter ──────────────────────────────
    "S6_PerMillimeter": [
        "Escape route one: get more out of every millimeter. Faster wires, and more of them. "
        "HBM4 doubled the count, from one thousand twenty four to two thousand forty eight.",
        "Another idea is to change how the two sides talk. Put a custom logic chip at the bottom "
        "of the memory stack, move the memory controller down into it, "
        "and connect to the processor with a narrow, very fast link.",
        "Marvell says its version of this can free up to a quarter more room for compute, "
        "and cut interface power by up to seventy percent. Those are the company's own figures.",
    ],
    # ── 7. Escape two: go up ────────────────────────────────────────────
    "S7_GoUp": [
        "Escape route two is more radical. Why use the edge at all? Put the memory on top "
        "of the processor, and the connections can use the whole area.",
        "The catch is heat. The memory is now a blanket over the hottest thing in the package. "
        "In a simulation study from the research center imec, the peak temperature jumped "
        "from sixty nine degrees Celsius to a hundred and forty two.",
        "They got it back down to about seventy one, with a list of fixes that included running "
        "the processor at half its clock speed. That cost twenty eight percent of its performance. "
        "Promising, but not free.",
    ],
    # ── 8. Escape three: light, or stay on the chip ─────────────────────
    "S8_Elsewhere": [
        "Escape route three: use light. Optical links can push a lot of data through each millimeter, "
        "and carry it much farther. So network links could take less coast, "
        "and some memory could sit farther away. The price is extra parts that turn "
        "electricity into light and back.",
        "Or don't cross a shoreline at all: keep the memory on the compute chip itself. "
        "Cerebras builds a chip the size of a whole wafer, with forty four gigabytes of memory "
        "on board, rated at twenty one petabytes per second.",
        "The catch shows up right away. Our seventy gigabyte model doesn't fit on one. "
        "Memory on the chip is blazingly fast, and small.",
    ],
    # ── 9. Payoff ───────────────────────────────────────────────────────
    "S9_Payoff": [
        "So, back to the question. Why does a chip that does two quadrillion operations a second "
        "write only about forty eight tokens a second?",
        "Because every token means reading the whole model, and the model comes in through the edge.",
        "Everything we saw is a move on these two lines. Shrink the model, with fewer bytes per weight. "
        "Send more through each millimeter. Or find more millimeters, "
        "even by folding into the third dimension.",
        "Compute fills the area. Data comes in through the edge. That's the shoreline problem.",
    ],
}

SCENE_ORDER = list(NARRATION.keys())
